"""10-variant escalating-variance tournament (`./film <film> variants`).

Workflow:
  1. Stage 1 (Diverge 1..10): `films/<film>/variants.py` defines `variants()` returning 10 short (~8-20s)
     playable audition scenes (`v01`..`v10`) on the essay's crux beat, ordered monotonically from `variance = 1`
     (clean canonical execution) to `variance = 10` (formal wildcard). Each variant names its `pitch` and its
     single sharpest standalone invention (`stealable`).
  2. Stop & Triage: `./film <film> variants` audits all 10, renders each with its own spatialized foley into
     `films/<film>/out/variants/`, and builds `REVIEW-variants.html` so Dave can pick the winning base and mark
     favorite parts to steal.
  3. Stage 2 (Synthesize): Fold the best compatible parts from the runner-up variants into the winning spine,
     record the synthesis table in `PRODUCTION_LOG.md`, and build the full film.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw

from . import craft
from .engine import FPS, font, render_scene, zoom_of
from .project import ROOT

MASTER_AF = "volume=3dB,alimiter=limit=0.84:level=disabled:attack=2:release=60"
SELF = [sys.executable, os.path.join(ROOT, "film")]


def load_variant_classes(film) -> list:
    vpath = os.path.join(film.dir, "variants.py")
    if not os.path.isfile(vpath):
        raise SystemExit(
            f"No variants.py in films/{film.name}/ (expected {os.path.relpath(vpath, ROOT)}).\n"
            f"Copy films/_template/variants.py or define variants() returning 10 Scene classes (v01..v10)."
        )
    if film.dir not in sys.path:
        sys.path.insert(0, film.dir)
    spec = importlib.util.spec_from_file_location(f"variants_{film.name.strip('_')}", vpath)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "variants"):
        raise SystemExit(f"{os.path.relpath(vpath, ROOT)} must define variants() returning [V01, ..., V10].")
    cs = list(mod.variants())
    seen: set[str] = set()
    for c in cs:
        if c.name in seen:
            raise SystemExit(f'Two variants are both named "{c.name}". Variant names must be unique (v01..v10).')
        seen.add(c.name)
    return cs


def tier_for_variance(v: int) -> str:
    if v <= 3:
        return "Tier 1 (V01-V03): Low variance - canonical tactile craft"
    if v <= 6:
        return "Tier 2 (V04-V06): Medium variance - structural and spatial shifts"
    return "Tier 3 (V07-V10): High variance - alternate worlds and wildcards"


def audit_variants(film) -> dict:
    classes = load_variant_classes(film)
    errors: list[str] = []
    warnings: list[str] = []

    if len(classes) != 10:
        warnings.append(f"Expected 10 escalating-variance versions (v01..v10), found {len(classes)}.")

    ranks = [getattr(c, "variance", None) for c in classes]
    expected = list(range(1, len(classes) + 1))
    if ranks != expected:
        errors.append(
            f"variants() must be ordered strictly by variance = 1..{len(classes)} (got {ranks})."
        )

    built = []
    surfaces: set[str] = set()
    light_keys: set[tuple] = set()
    zooms: list[float] = []

    for c in classes:
        pitch = str(getattr(c, "pitch", "") or "").strip()
        steal = str(getattr(c, "stealable", "") or "").strip()
        if not pitch:
            warnings.append(f"{c.name}: missing `pitch` one-liner describing what this variant tests.")
        if not steal:
            warnings.append(f"{c.name}: missing `stealable` one-liner naming the best standalone part to harvest.")
        for field_nm, val in (("pitch", pitch), ("stealable", steal)):
            if "—" in val or "–" in val:
                warnings.append(f"{c.name}: em/en dash in `{field_nm}` (violates writing rules).")
            if craft.NOT_BUT_RE.search(val):
                warnings.append(f"{c.name}: 'not X, but Y' setup in `{field_nm}`.")

        sc = c()
        built.append(sc)
        e, w = craft.audit_scene(sc)
        errors.extend(e)
        warnings.extend(w)

        if sc.dur < 4.0 or sc.dur > 30.0:
            warnings.append(
                f"{sc.name} ({sc.dur:.1f}s): keep audition variants between 5s and 25s on the crux beat "
                f"so all 10 can be watched side-by-side in two minutes."
            )

        surfaces.add(str(getattr(sc, "surface", "custom_scene")))
        tod = round(float(getattr(sc, "tod", -1.0)), 2)
        custom_lamp = type(sc).lamp_gain is not getattr(type(sc).__mro__[1], "lamp_gain", None) if hasattr(sc, "lamp_gain") else False
        light_keys.add((tod, custom_lamp, bool(getattr(sc, "blinds", None))))
        zooms.append(round(zoom_of(sc.camera(0.0)), 2))
        zooms.append(round(zoom_of(sc.camera(max(0.0, sc.dur - 0.05))), 2))

    if len(classes) >= 6 and len(surfaces) < 2:
        warnings.append(
            f"All {len(classes)} variants use surface={next(iter(surfaces))!r}; push V06..V10 into genuinely "
            f"different worlds (surface='paper'|'slate'|'blueprint'|'ledger' or custom engine.Scene)."
        )
    if len(classes) >= 6 and len(light_keys) < 2:
        warnings.append(
            "All variants share identical lighting; vary tod, lamp switches, or blinds across the variance ladder."
        )
    if zooms and (max(zooms) - min(zooms) < 0.20) and len(classes) >= 6:
        warnings.append(
            "Camera zoom barely varies across V01..V10; contrast wide architectural/diptych framing with macro detail."
        )

    return {"errors": errors, "warnings": warnings, "classes": classes, "scenes": built}


def sheet_variants(film, names: list[str] | None = None) -> str:
    classes = load_variant_classes(film)
    by_name = {c.name: c for c in classes}
    chosen = [by_name[n] for n in names] if names else classes
    stills_dir = os.path.join(film.stills, "variants")
    os.makedirs(stills_dir, exist_ok=True)

    for c in chosen:
        sc = c()
        n = 6
        t0, t1 = min(0.25, sc.dur * 0.1), max(0.3, sc.dur - 0.18)
        cols, rows = 3, 2
        sheet = np.zeros((rows * 360, cols * 640, 3), np.uint8)
        for i in range(n):
            tt = t0 + (t1 - t0) * i / max(1, n - 1)
            fr = cv2.resize(sc.frame(tt), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.putText(fr, f"{tt:.1f}s", (8, 350), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            sheet[(i // cols) * 360 : (i // cols + 1) * 360, (i % cols) * 640 : (i % cols + 1) * 640] = fr
        sp = os.path.join(stills_dir, f"{sc.name}_sheet.jpg")
        Image.fromarray(sheet).save(sp, quality=84)
        print(f"{sc.name:<6} var={getattr(c, 'variance', '?'):>2}/10  {sc.dur:4.1f}s -> {os.path.relpath(sp, ROOT)}")

    # Always write a 2x5 overview board across all variants so all 10 directions can be compared in one frame
    cols = 2
    rows = (len(classes) + cols - 1) // cols
    tw, th = 640, 360
    board = Image.new("RGB", (cols * tw, rows * th), (14, 14, 13))
    bd = ImageDraw.Draw(board)
    f_lbl = font("mono_b", 15)
    for idx, c in enumerate(classes):
        sc = c()
        t_hero = min(max(0.4, sc.dur * 0.78), max(0.0, sc.dur - 0.25))
        tile = Image.fromarray(cv2.resize(sc.frame(t_hero), (tw, th), interpolation=cv2.INTER_AREA))
        ox, oy = (idx % cols) * tw, (idx // cols) * th
        board.paste(tile, (ox, oy))
        bd.rectangle([ox, oy, ox + tw, oy + 28], fill=(12, 12, 12))
        hdr = f"{sc.name.upper()} [VAR {getattr(c, 'variance', idx + 1):02d}/10]  {getattr(c, 'pitch', '')[:58]}"
        bd.text((ox + 10, oy + 6), hdr, font=f_lbl, fill=(242, 238, 228))
    board_path = os.path.join(stills_dir, "board.jpg")
    board.save(board_path, quality=86)
    print(f"board  -> {os.path.relpath(board_path, ROOT)}")
    return board_path


def _render_one_variant(film, cls, out_dir: str) -> None:
    from . import foley

    sc = cls()
    t0 = time.time()
    raw_mp4 = os.path.join(out_dir, f"{sc.name}.raw.mp4")
    final_mp4 = os.path.join(out_dir, f"{sc.name}.mp4")
    part_mp4 = os.path.join(out_dir, f"{sc.name}.mux.part.mp4")
    log_json = os.path.join(out_dir, f"{sc.name}.json")

    rc, n_frames = render_scene(sc, raw_mp4)
    if rc != 0:
        raise SystemExit(f"{sc.name} FAILED: video encoder exited {rc}")

    ev_log = dict(dur=sc.dur, frames=n_frames, sfx=sc.sfx, caps=sc.caps, cue=sc.cue)
    with open(log_json, "w") as fh:
        json.dump(ev_log, fh)

    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "order.json"), "w") as fh:
            json.dump([sc.name], fh)
        with open(os.path.join(tmp, f"{sc.name}.json"), "w") as fh:
            json.dump(ev_log, fh)
        with contextlib.redirect_stdout(io.StringIO()):
            foley.build(tmp + "/")
        wav_path = os.path.join(tmp, "foley_bus.wav")
        af = getattr(film.mod, "MASTER_AF", MASTER_AF)
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-y", "-loglevel", "error",
                "-i", raw_mp4, "-i", wav_path,
                "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", af, "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                "-shortest", "-movflags", "+faststart", part_mp4,
            ],
            stdin=subprocess.DEVNULL,
            check=True,
        )

    os.remove(raw_mp4)
    os.replace(part_mp4, final_mp4)
    v_rank = getattr(cls, "variance", 0)
    print(f"{sc.name:<6} var={v_rank:>2}/10  {n_frames:4d} frames  {time.time() - t0:4.1f}s -> {os.path.relpath(final_mp4, ROOT)}", flush=True)


def build_variants_review_page(film, classes: list, out_dir: str) -> str:
    from tools import build_review_page

    items = []
    for idx, c in enumerate(classes):
        mp4 = os.path.join(out_dir, f"{c.name}.mp4")
        if not os.path.isfile(mp4):
            continue
        v = int(getattr(c, "variance", idx + 1))
        slug = getattr(c, "slug", "")
        label = f"{c.name.upper()} - {slug}" if slug else c.name.upper()
        items.append({
            "group": tier_for_variance(v),
            "label": label,
            "path": mp4,
            "variance": v,
            "note": str(getattr(c, "pitch", "") or ""),
            "stealable": str(getattr(c, "stealable", "") or ""),
            "wide": True,
        })

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w") as fh:
        json.dump(items, fh, indent=2)

    html_path = os.path.join(out_dir, "REVIEW-variants.html")
    with open(html_path, "w") as fh:
        fh.write(build_review_page.build_html(items, f"{film.title} - 10 Increasing-Variance Versions", html_path))
    return html_path


def render_variants(film, names: list[str] | None = None, jobs: int = 1, worker: bool = False) -> str | None:
    classes = load_variant_classes(film)
    by_name = {c.name: c for c in classes}
    if names:
        for nm in names:
            if nm not in by_name:
                raise SystemExit(f'No variant "{nm}" in {film.name}. Variants: {" ".join(by_name)}')
    chosen = [by_name[n] for n in names] if names else classes

    if not worker:
        rep = audit_variants(film)
        for w in rep["warnings"]:
            print("  warn: ", w)
        for e in rep["errors"]:
            print("  ERROR:", e)
        if rep["errors"]:
            raise SystemExit(1)

    out_dir = os.path.join(film.out, "variants")
    os.makedirs(out_dir, exist_ok=True)

    if jobs > 1 and len(chosen) > 1 and not worker:
        from . import desk
        desk.master()
        bins: list[list[str]] = [[] for _ in range(min(jobs, len(chosen)))]
        for idx, c in enumerate(chosen):
            bins[idx % len(bins)].append(c.name)
        procs = [subprocess.Popen(SELF + [film.name, "variants", "--worker"] + b) for b in bins if b]
        if any(p.wait() != 0 for p in procs):
            raise SystemExit("A variant render worker failed.")
    else:
        for c in chosen:
            _render_one_variant(film, c, out_dir)

    if worker:
        return None

    html_path = build_variants_review_page(film, classes, out_dir)
    rel_html = os.path.relpath(html_path, ROOT)
    print(f"review -> {rel_html}")
    print("Stage 1 complete: show REVIEW-variants.html to Dave so he picks the base winner and favorite parts to steal.")
    return html_path
