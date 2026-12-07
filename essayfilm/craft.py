"""Static craft and mechanical audit for essay-film scenes (`./film <film> audit`).

Checks `docs/CRAFT.md` and `docs/GOTCHAS.md` rules directly against scene objects in milliseconds,
before spending minutes rendering frames:
  - Hard errors: 3-line captions; camera viewport stepping outside `plate.rect` (mirrored-edge bug).
  - Craft & style warnings: missing/unfilled `PRODUCTION_LOG.md` sections; em/en dashes or "not X, but Y"
    in captions; cold-viewer reading speed; synchronized robotic keyframes (prop + camera + caption on one
    frame); competing simultaneous foreground actions; fast camera pans over newly arriving captions;
    cross-cut eye-trace jumps (> 960 px screen distance); dense un-thinned foley crowds; long scenes with
    zero quiet breathing holds.
"""
from __future__ import annotations

import ast
import inspect
import math
import os
import re
import textwrap
import numpy as np

from .editorial import is_animated_image
from .engine import H, W, cap_sprite, xf


NOT_BUT_RE = re.compile(r"\bnot\s+(?:just\s+|only\s+|merely\s+)?[^,.;:]{2,40},\s*(?:but|it's|it\s+is|they're)\b", re.I)
DEBRIS_RE = re.compile(
    r"(?:^\s*VERSE\s+(?:[IVX]+|\d+)(?:\s|$|[•·:])|^\s*SOURCE\s*:?\s*$|\bBUILT\s+ENTIRELY\s+IN\s+CODE\b|\bEVERY\s+WORD\s+IS\s+EXACT\b)",
    re.I,
)


def audit_production_log(film_dir: str) -> list[str]:
    path = os.path.join(film_dir, "PRODUCTION_LOG.md")
    if not os.path.isfile(path):
        return ["PRODUCTION_LOG.md is missing (start it before writing scenes: see docs/CRAFT.md §0)."]
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    notes: list[str] = []
    if "(fill in before coding scenes)" in txt:
        notes.append("PRODUCTION_LOG.md still has unfilled `(fill in before coding scenes)` placeholders.")
    low = txt.lower()
    for label, keys in (
        ("topic reading", ("what i read", "topic reading", "sources read")),
        ("rejected/variant directions", ("rejected", "structural directions", "variants", "escalating-variance")),
        ("non-essay prop text", ("prop text", "not from the essay")),
    ):
        if not any(k in low for k in keys):
            notes.append(f"PRODUCTION_LOG.md has no `{label}` section.")
    if os.path.isfile(os.path.join(film_dir, "variants.py")):
        if not any(k in low for k in ("favorite parts", "synthesis", "stolen inventions")):
            notes.append("PRODUCTION_LOG.md has no `favorite-parts synthesis` section (see docs/CRAFT.md §0).")
        if "(stop after ./film" in low or "(awaiting dave" in low:
            notes.append("PRODUCTION_LOG.md synthesis section is still awaiting Dave's variant pick and favorite-parts harvest.")
    return notes


def check_plate_bounds(sc) -> list[str]:
    """Ensure camera(t) never sees outside `sc.plate.rect` (which reflects at the border)."""
    if getattr(sc, "plate", None) is None:
        return []
    x0, y0, x1, y1 = sc.plate.rect
    corners = ((0.0, 0.0), (float(W), 0.0), (0.0, float(H)), (float(W), float(H)))
    worst = [0.0, 0.0, 0.0, 0.0]  # left, top, right, bottom overshoot in world units
    worst_t = 0.0
    steps = max(2, int(math.ceil(max(sc.dur, 0.5) / 0.25)) + 1)
    for i in range(steps):
        t = sc.dur * i / (steps - 1)
        Ci = np.linalg.inv(sc.camera(t))
        for sx, sy in corners:
            wx, wy = xf(Ci, sx, sy)
            over = (x0 - wx, y0 - wy, wx - x1, wy - y1)
            for k in range(4):
                if over[k] > worst[k]:
                    worst[k] = over[k]
                    worst_t = t
    if max(worst) > 2.0:
        need = (
            int(math.floor(x0 - max(0.0, worst[0]) - 20)),
            int(math.floor(y0 - max(0.0, worst[1]) - 20)),
            int(math.ceil(x1 + max(0.0, worst[2]) + 20)),
            int(math.ceil(y1 + max(0.0, worst[3]) + 20)),
        )
        return [
            f"{sc.name}: camera sees outside plate.rect {sc.plate.rect} around t={worst_t:.1f}s "
            f"(mirrored-edge bug; widen rect to at least {need})."
        ]
    return []


def audit_scene(sc) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    errors.extend(check_plate_bounds(sc))

    # 1. Captions: line count, voice/punctuation rules, reading floor
    for a, b, tx in sc.caps:
        if cap_sprite(tx).nlines > 2:
            errors.append(f"{sc.name} [{a:.1f}s]: 3-line caption (split or use capx): {tx[:68]!r}")
        if "—" in tx or "–" in tx:
            warnings.append(f"{sc.name} [{a:.1f}s]: em/en dash in caption (violates writing rules): {tx[:68]!r}")
        if NOT_BUT_RE.search(tx):
            warnings.append(f"{sc.name} [{a:.1f}s]: 'not X, but Y' setup in caption: {tx[:68]!r}")
        words = len(tx.replace("*", "").split())
        shown = b - a + 0.14
        if words >= 5 and shown < max(1.8, words * 0.26):
            warnings.append(f"{sc.name} [{a:.1f}s]: fast caption ({words} words in {shown:.2f}s < 0.26s/word): {tx[:55]!r}")

    actions = getattr(sc, "actions", [])
    fg_actions = [ac for ac in actions if ac.get("fg", True)]
    keys = getattr(sc, "keys", [])

    # 2. Overlapping action (`CRAFT.md` §5): ban robotic triple synchronization (cap + cam key + prop at identical t)
    cap_starts = [a for a, _, _ in sc.caps if a > 0.05]
    key_starts = [k[0] for k in keys if k[0] > 0.05 and k[0] < sc.dur - 0.05]
    act_starts = [ac["t0"] for ac in fg_actions if ac["t0"] > 0.05]
    for tc in cap_starts:
        near_key = any(abs(tk - tc) < 0.04 for tk in key_starts)
        near_act = any(abs(ta - tc) < 0.04 for ta in act_starts)
        if near_key and near_act:
            warnings.append(
                f"{sc.name} [{tc:.2f}s]: caption, camera key, and prop action all start on the same frame "
                f"(stagger by 0.15-0.35s for overlapping action; see CRAFT.md §5)."
            )

    # 3. Staging (`CRAFT.md` §5): simultaneous foreground actions competing for the eye
    for i in range(len(fg_actions)):
        for j in range(i + 1, len(fg_actions)):
            a1, a2 = fg_actions[i], fg_actions[j]
            ov = min(a1["t1"], a2["t1"]) - max(a1["t0"], a2["t0"])
            if ov > 0.30:
                warnings.append(
                    f"{sc.name} [{max(a1['t0'], a2['t0']):.1f}s]: competing foreground actions `{a1['kind']}` and "
                    f"`{a2['kind']}` overlap by {ov:.2f}s (sequence one focal action at a time)."
                )
                break

    # 4. Nothing new during a fast camera move (`GOTCHAS.md` & `CRAFT.md` §4)
    for a, _, tx in sc.caps:
        if a + 0.5 <= sc.dur:
            C0, C1 = sc.camera(a), sc.camera(a + 0.5)
            p0, p1 = xf(C0, 0.0, 0.0), xf(C1, 0.0, 0.0)
            shift = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            if shift > 320.0:
                warnings.append(
                    f"{sc.name} [{a:.1f}s]: fast camera move ({shift:.0f}px/0.5s) while caption opens "
                    f"(settle camera before bringing in text, or use s.point())."
                )

    # 5. Foley crowd clutter & breathing holds (`CRAFT.md` §4 & §6)
    loud_hits = sorted(
        t for (t, nm, kw) in sc.sfx
        if nm != "write" and float(kw.get("vol", 1.0)) >= 0.70
    )
    for idx, t0 in enumerate(loud_hits):
        in_1s = sum(1 for t1 in loud_hits[idx:] if t1 - t0 <= 1.0)
        if in_1s > 5:
            warnings.append(
                f"{sc.name} [{t0:.1f}s]: {in_1s} loud foley hits within 1.0s "
                f"(thin crowd vol to <= 0.4 after the first 4-5 hero impacts; see CRAFT.md §6)."
            )
            break

    if sc.dur > 40.0 and sc.caps:
        gaps = [sc.caps[0][0]] + [sc.caps[i + 1][0] - sc.caps[i][1] for i in range(len(sc.caps) - 1)] + [sc.dur - sc.caps[-1][1]]
        if max(gaps) < 1.2:
            warnings.append(
                f"{sc.name} ({sc.dur:.1f}s): wall-to-wall captions with no >= 1.2s quiet hold "
                f"(add an aspect-to-aspect s.breath() so dense argument can land)."
            )

    warnings.extend(audit_diptych_redundancy(sc))

    return errors, warnings


def _non_docstring_literals(tree: ast.AST) -> list[str]:
    doc_nodes: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                doc_nodes.add(id(first.value))
    out: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_nodes:
            out.append(node.value)
    return out


def audit_diptych_redundancy(sc) -> list[str]:
    """McCloud / Farocki rule: in a diptych (`diegetic_text` + `paint_visual`), the visual stage must not
    parrot verbatim multi-word sentences from the prose column (`sc.caps`).
    """
    if not getattr(sc, "diegetic_text", False) or not getattr(sc, "caps", None):
        return []
    fn = getattr(sc.__class__, "paint_visual", None)
    if fn is None:
        return []
    try:
        src = textwrap.dedent(inspect.getsource(fn))
        tree = ast.parse(src)
    except (OSError, TypeError, SyntaxError):
        return []
    norm = lambda s: re.sub(r"\s+", " ", s.strip().lower().replace("’", "'"))
    cap_texts = [norm(tx) for _a, _b, tx in sc.caps if len(tx.strip()) >= 16]
    notes: list[str] = []
    for lit in _non_docstring_literals(tree):
        nl = norm(lit)
        alpha_n = sum(ch.isalpha() for ch in nl)
        if alpha_n < 16 or len(nl.split()) < 4:
            continue
        if any(nl in ct for ct in cap_texts):
            notes.append(
                f"{sc.name}: visual stage repeats verbatim prose phrase {lit[:56]!r} "
                f"(keep visualizations silent/interdependent rather than repeating the prose column)."
            )
    return notes


def audit_animated_assets(film_dir: str) -> list[str]:
    """Ensure multi-frame `.gif`/`.webp` files in `assets/` are played via animated media (`GifClip`/`ImageSequence`),
    never frozen on frame 0 via static `Image.open`.
    """
    assets_dir = os.path.join(film_dir, "assets")
    if not os.path.isdir(assets_dir):
        return []
    anim_files = sorted(
        fn for fn in os.listdir(assets_dir)
        if os.path.splitext(fn)[1].lower() in (".gif", ".webp")
        and is_animated_image(os.path.join(assets_dir, fn))
    )
    if not anim_files:
        return []
    py_sources: dict[str, str] = {}
    for fn in os.listdir(film_dir):
        if fn.endswith(".py"):
            p = os.path.join(film_dir, fn)
            if os.path.isfile(p):
                with open(p, encoding="utf-8", errors="replace") as fh:
                    py_sources[fn] = fh.read()
    all_code = "\n".join(py_sources.values())
    has_anim_player = any(tok in all_code for tok in ("paste_gif", "paste_animated_gif", "GifClip", "get_gif_clip", "ImageSequence"))
    notes: list[str] = []
    for af in anim_files:
        referring = [code for code in py_sources.values() if af in code]
        if referring and not has_anim_player:
            notes.append(
                f"assets/{af} is a multi-frame animation, but film `.py` files do not use `GifClip`/`paste_gif`/`ImageSequence` "
                f"(static `Image.open` freezes on frame 0)."
            )
    return notes


def audit_editorial_debris(film_dir: str) -> list[str]:
    """Tufte / Berger rule: warn on administrative debris or self-referential internal-monologue chrome
    (`'VERSE I'`, `'SOURCE:'`, `'BUILT ENTIRELY IN CODE'`, `'EVERY WORD IS EXACT'`) in active scene files.
    """
    notes: list[str] = []
    for fn in sorted(os.listdir(film_dir)):
        if not fn.endswith(".py") or fn in ("variants.py", "essay_data.py"):
            continue
        p = os.path.join(film_dir, fn)
        if not os.path.isfile(p):
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                tree = ast.parse(fh.read(), filename=fn)
        except (OSError, SyntaxError):
            continue
        for lit in _non_docstring_literals(tree):
            if DEBRIS_RE.search(lit):
                notes.append(
                    f"{fn}: administrative/meta label {lit[:54]!r} on screen "
                    f"(omit 'VERSE N', 'SOURCE:', and self-referential process slogans)."
                )
    return notes


def audit_eye_trace(scenes: list) -> list[str]:
    """Check Murch eye-trace across hard scene cuts (`fin == 0` on incoming scene)."""
    notes: list[str] = []
    for i in range(len(scenes) - 1):
        s_out, s_in = scenes[i], scenes[i + 1]
        if getattr(s_in, "fin", 0.0) > 0.25:
            continue
        out_acts = [a for a in getattr(s_out, "actions", []) if a.get("fg", True)]
        in_acts = [a for a in getattr(s_in, "actions", []) if a.get("fg", True) and a["t0"] <= 1.5]
        if not out_acts or not in_acts:
            continue
        last_xy = out_acts[-1]["xy"]
        first_xy = in_acts[0]["xy"]
        sx0, sy0 = xf(s_out.camera(s_out.dur), last_xy[0], last_xy[1])
        sx1, sy1 = xf(s_in.camera(max(0.0, in_acts[0]["t0"])), first_xy[0], first_xy[1])
        dist = math.hypot(sx1 - sx0, sy1 - sy0)
        if dist > 960.0:
            notes.append(
                f"cut {s_out.name} -> {s_in.name}: eye-trace jumps {dist:.0f}px across hard cut "
                f"from ({sx0:.0f},{sy0:.0f}) to ({sx1:.0f},{sy1:.0f}); consider leading the eye or adding a short fade/hold."
            )
    return notes


def audit_essay_assets(film_dir: str) -> list[str]:
    """Warn if `films/<film>/assets/` has extracted essay images neither used in scene `.py` files nor logged."""
    assets_dir = os.path.join(film_dir, "assets")
    if not os.path.isdir(assets_dir):
        return []
    imgs = sorted(
        fn for fn in os.listdir(assets_dir)
        if os.path.splitext(fn)[1].lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif")
    )
    if not imgs:
        return []
    corpus = ""
    for fn in os.listdir(film_dir):
        if fn.endswith(".py") or fn == "PRODUCTION_LOG.md":
            p = os.path.join(film_dir, fn)
            if os.path.isfile(p):
                with open(p, encoding="utf-8", errors="replace") as fh:
                    corpus += "\n" + fh.read()
    unused = [fn for fn in imgs if fn not in corpus]
    if unused:
        return [
            f"assets/ has {len(unused)} extracted essay image(s) neither used in scenes nor noted in PRODUCTION_LOG.md: "
            + ", ".join(unused)
        ]
    return []


def audit_film(film) -> dict[str, list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if film.name != "_template":
        warnings.extend(audit_production_log(film.dir))
        warnings.extend(audit_essay_assets(film.dir))
        warnings.extend(audit_animated_assets(film.dir))
        warnings.extend(audit_editorial_debris(film.dir))
    built = [cls() for cls in film.scenes()]
    for sc in built:
        e, w = audit_scene(sc)
        errors.extend(e)
        warnings.extend(w)
    warnings.extend(audit_eye_trace(built))
    return {"errors": errors, "warnings": warnings}
