"""9:16 vertical short-form renderer (`./film short <spec.json>`).

Bakes in every mechanical and craft rule from `docs/SHORT_FORM.md`, `docs/MUSIC_AND_SUNO.md`,
`docs/CRAFT.md`, and `docs/GOTCHAS.md`:
  - 1080x1920 canvas with vertical shade gradient (no rectangular text plates over busy backgrounds)
    and platform safe margins (`x = 64..924`, top `240 px`, bottom `470 px`, right `156 px` clear).
  - 108 px sentence-case headline (max 3 lines) + optional secondary stone line + optional mono chips.
  - 86 px running captions (full-line or word-by-word `#ffffff` newest / `#cfcabf` prior), with
    automatic `0.36s` pre-cut linger clearance so captions never bleed 1 frame across a cut.
  - Built-in `spotlight:` micro-to-macro card (shows 2-4 overview rows, then zooms/expands one hero
    row at 46 px / 34 px instead of unreadable 26 px stacked rows) and `card:` closing slate.
  - Direct integration with `essayfilm` scenes (`scene:<film>:<scene>:<t0>`) alongside `image:<path>`
    and `video:<path>[:<t0>]` (`"freeze": true` holds frame 0 of the clip itself).
  - Beat-synced shot timing from `tools/song_map.py` JSON (`beats` / `bars`), per-beat zoom bounce
    permanently off, and at most one 4-frame snap zoom rendered with 12 motion-blur sub-windows.
  - Pre-render hard gates: `same_scene_check` (no jump-backs), `clip-faults.json` blocklist, 24 fps
    clip auto-matching, `ends_in_speech` 20 ms RMS check on voice shots, 0.28 s/word title floor,
    full-bitrate `-nostdin` H.264 encode, `-14.0 LUFS` two-pass loudness, check sheet `.jpg`, and
    shot timing `.json` compatible with `tools/check_video.py cuts`.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import project
from .craft import NOT_BUT_RE
from .project import ROOT

W, H, SR = 1080, 1920, 48000
X0, X1 = 64, 924
MAX_W = X1 - X0
TOP_Y, BOT_Y = 262, H - 470

INK = (8, 8, 9)
INK_CARD = (20, 20, 19)
PAPER = (255, 255, 255)
CREAM = (241, 240, 234)
STONE = (207, 202, 191)
SMOKE = (142, 144, 140)
ACCENT = (226, 78, 27)
LINE = (44, 44, 41)

SHADE_STOPS = ((0.0, 0.55), (0.26, 0.0), (0.46, 0.0), (0.74, 0.86), (1.0, 0.90))
SNAP_FRAMES = 4
SNAP_BLUR = 12
SNAP_PUSH = 0.04
CAPTION_LINGER = 0.30
PRE_CUT_CLEARANCE = 0.36
TARGET_LUFS = -14.0

FONTS_DIR = os.path.join(ROOT, "fonts")
FONT_SANS = os.path.join(FONTS_DIR, "lmsans10-bold.otf")
FONT_SERIF = os.path.join(FONTS_DIR, "Newsreader-Bold.ttf")
FONT_MONO = os.path.join(FONTS_DIR, "JBMono-Medium.ttf")
_fc: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]


def _ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3.0 - 2.0 * x)


def _ease_out(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 1.0 - (1.0 - x) ** 3


def _build_shade() -> np.ndarray:
    y = np.linspace(0.0, 1.0, H, dtype=np.float32)
    xs = [s[0] for s in SHADE_STOPS]
    ys = [s[1] for s in SHADE_STOPS]
    alpha = np.interp(y, xs, ys).astype(np.float32)
    return (1.0 - alpha)[:, None, None]


SHADE_MULT = _build_shade()


def wrap_lines(text: str, fnt: ImageFont.FreeTypeFont, max_w: int = MAX_W) -> list[str]:
    out: list[str] = []
    for raw in text.split("|"):
        words = raw.strip().split()
        cur = ""
        for w in words:
            cand = (cur + " " + w).strip()
            if fnt.getlength(cand) <= max_w or not cur:
                cur = cand
            else:
                out.append(cur)
                cur = w
        if cur:
            out.append(cur)
    return out


def probe_clip_fps_and_size(path: str) -> tuple[float, int, int, float]:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate:format=duration",
            "-of", "json", path,
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(r.stdout)
    st = info["streams"][0]
    n, d = (int(x) for x in st["r_frame_rate"].split("/"))
    return n / float(d or 1), int(st["width"]), int(st["height"]), float(info.get("format", {}).get("duration", 0.0))


def resolve_path(spec_dir: str, p: str) -> str:
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(spec_dir, p))


def parse_src(src: str) -> tuple[str, str, float]:
    """Return (kind, target, start_sec). For `scene:film:sc:1.5`, target is `film:sc`."""
    if src.startswith("card:") or src == "card":
        return "card", "", 0.0
    if src.startswith("spotlight:") or src == "spotlight":
        return "spotlight", "", 0.0
    if src.startswith("image:"):
        return "image", src[len("image:") :], 0.0
    if src.startswith("video:"):
        rest = src[len("video:") :]
        m = re.match(r"^(.*):([0-9]+(?:\.[0-9]+)?)$", rest)
        return ("video", m.group(1), float(m.group(2))) if m else ("video", rest, 0.0)
    if src.startswith("scene:"):
        parts = src.split(":")
        film_sc = f"{parts[1]}:{parts[2]}"
        t0 = float(parts[3]) if len(parts) > 3 else 0.0
        return "scene", film_sc, t0
    raise ValueError(f"Unknown shot `src`: {src!r} (use image:, video:, scene:, spotlight:, or card:)")


def compute_shot_times(spec: dict, spec_dir: str) -> tuple[list[dict], float, dict | None]:
    smap = None
    if spec.get("song_map"):
        smap = json.load(open(resolve_path(spec_dir, spec["song_map"]), encoding="utf-8"))
    shots_out: list[dict] = []
    if smap and any(("beats" in s or "bars" in s) for s in spec["shots"]):
        beats = smap["beats"]
        bpb = int(smap.get("beats_per_bar", 4))
        first_bar = int(spec.get("first_bar", 0))
        bars = smap.get("bars") or beats[::bpb]
        b0_time = bars[min(first_bar, len(bars) - 1)]
        idx = int(np.argmin([abs(b - b0_time) for b in beats]))
        pre_roll = float(spec.get("pre_roll", 0.04))
        origin = max(0.0, beats[idx] - pre_roll)
        cur_beat = idx
        t = 0.0
        for sh in spec["shots"]:
            if "seconds" in sh:
                dur = float(sh["seconds"])
            else:
                nb = int(round(float(sh.get("beats", float(sh.get("bars", 1)) * bpb))))
                nxt = min(len(beats) - 1, cur_beat + nb)
                end_song_t = beats[nxt] if cur_beat + nb < len(beats) else (beats[-1] + (cur_beat + nb - len(beats) + 1) * (60.0 / smap["tempo"]))
                dur = max(0.2, (end_song_t - origin) - t)
                cur_beat += nb
            shots_out.append({**sh, "start": round(t, 4), "dur": round(dur, 4), "end": round(t + dur, 4)})
            t += dur
        if spec.get("tail"):
            shots_out[-1]["dur"] = round(shots_out[-1]["dur"] + float(spec["tail"]), 4)
            shots_out[-1]["end"] = round(shots_out[-1]["start"] + shots_out[-1]["dur"], 4)
            t += float(spec["tail"])
        return shots_out, round(t, 4), {**smap, "_origin": origin}

    t = 0.0
    for sh in spec["shots"]:
        dur = float(sh.get("seconds", 2.4))
        shots_out.append({**sh, "start": round(t, 4), "dur": round(dur, 4), "end": round(t + dur, 4)})
        t += dur
    return shots_out, round(t, 4), smap


def _end_box(sh: dict) -> tuple[float, float, float] | None:
    if sh.get("snap"):
        sx, sy, sh_h = sh["snap"]
        return (float(sx), float(sy), float(sh_h) * (1.0 - SNAP_PUSH))
    if sh.get("box"):
        b = sh["box"][1]
        return (float(b[0]), float(b[1]), float(b[2]))
    return None


def _start_box(sh: dict) -> tuple[float, float, float] | None:
    if sh.get("box"):
        a = sh["box"][0]
        return (float(a[0]), float(a[1]), float(a[2]))
    return None


def audit_short(spec: dict, spec_dir: str) -> dict[str, list[str]]:
    """Run all pre-render hard stops and craft warnings on a 9:16 short spec."""
    errors: list[str] = []
    warnings: list[str] = []
    shots, total_dur, _ = compute_shot_times(spec, spec_dir)

    title = spec.get("title", "").strip()
    if not title:
        errors.append("Missing `title` on frame 1 (every short requires an opening title).")
    else:
        lines = wrap_lines(title, _font(FONT_SANS, 90))
        if len(lines) > 3:
            errors.append(f"Opening `title` wraps to {len(lines)} lines at headline size (max 3 lines): {title!r}")
        title_dur = float(spec.get("title_seconds") or shots[0]["dur"])
        words = len(title.replace("|", " ").split())
        if words >= 4 and title_dur < words * 0.28 - 0.05:
            warnings.append(
                f"Opening title ({words} words) shows for {title_dur:.2f}s (< {words * 0.28:.2f}s floor at 0.28s/word)."
            )
        if "?" not in title and not title.lower().startswith(("this ", "how ", "why ", "what ", "which ", "who ")):
            warnings.append(
                f"Opening title {title!r} is a statement rather than a concrete Why/What/This hook (see SHORT_FORM.md §1)."
            )

    for field_nm, txt in [("title", title), ("title_2", spec.get("title_2", ""))] + [
        (f"caption@{c.get('from', 0)}", c.get("text", "")) for c in spec.get("captions", [])
    ]:
        if "—" in txt or "–" in txt:
            warnings.append(f"{field_nm}: contains em/en dash: {txt!r}")
        if NOT_BUT_RE.search(txt):
            warnings.append(f"{field_nm}: uses 'not X, but Y' setup: {txt!r}")

    # Load optional clip-faults blocklist
    faults_path = spec.get("clip_faults")
    faults = json.load(open(resolve_path(spec_dir, faults_path), encoding="utf-8")) if faults_path and os.path.exists(resolve_path(spec_dir, faults_path)) else {}

    snap_count = 0
    for i, sh in enumerate(shots):
        kind, target, t0 = parse_src(sh["src"])
        if sh.get("snap"):
            snap_count += 1
            snap_at = float(sh.get("snap_at", 0.35))
            if snap_at < 0.27 and i == 0:
                warnings.append(f"shot {i}: snap starts at {snap_at:.2f}s (< 8 frames of wide context before snap).")
        if kind == "card" and sh["dur"] < 3.5:
            warnings.append(f"shot {i} (card): holds {sh['dur']:.2f}s (< 3.5s minimum reading hold for new viewers).")
        if kind in ("image", "video"):
            full_p = resolve_path(spec_dir, target)
            if not os.path.isfile(full_p):
                errors.append(f"shot {i}: file not found: {full_p}")
                continue
            base_id = os.path.splitext(os.path.basename(full_p))[0]
            if base_id in faults or target in faults:
                errors.append(f"shot {i}: `{target}` is blocked in clip-faults ({faults.get(base_id) or faults.get(target)}).")
            if kind == "image" and not sh.get("fit") and not sh.get("box"):
                with Image.open(full_p) as im_chk:
                    iw, ih = im_chk.size
                if iw / float(max(ih, 1)) > 0.85:
                    warnings.append(
                        f"shot {i} ({target}): {iw}x{ih} image has no `\"fit\": \"card\"` and no `\"box\"`; "
                        f"a blind 9:16 center-crop can chop off graph axes or meme text."
                    )
            if kind == "video" and sh.get("sound", False) and not sh.get("freeze", False):
                # Check ends_in_speech via 20ms RMS windows around t0 + dur
                raw = subprocess.run(
                    [
                        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(max(0.0, t0)),
                        "-t", str(sh["dur"] + 0.25), "-i", full_p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-",
                    ],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                ).stdout
                a16 = np.frombuffer(raw, dtype=np.float32)
                if len(a16) >= 320 * 8:
                    step = 320
                    n_s = len(a16) // step
                    rms = np.sqrt(np.mean(a16[: n_s * step].reshape(n_s, step) ** 2, axis=1))
                    thresh = max(0.008, float(np.percentile(rms, 15)) * 2.5, float(np.percentile(rms, 95)) * 0.12)
                    cut_idx = min(n_s, int(round(sh["dur"] / 0.02)))
                    tail_max = float(rms[max(0, cut_idx - 7) : cut_idx].max()) if cut_idx > 0 else 0.0
                    if tail_max > thresh:
                        errors.append(
                            f"shot {i} ({target}): voice shot ends in active speech at {t0 + sh['dur']:.2f}s "
                            f"(tail_rms={tail_max:.4f} > {thresh:.4f}; pad >= 0.15s after speech drops)."
                        )

        # Same-scene jump-back check (`GOTCHAS.md` / `SHORT_FORM.md` §3.5)
        if i > 0:
            prev = shots[i - 1]
            pk, pt, pt0 = parse_src(prev["src"])
            if pk == kind and pt == target and kind in ("image", "video", "scene"):
                if kind == "video" and not prev.get("freeze") and t0 < pt0 + prev["dur"] - 0.05:
                    errors.append(
                        f"shots {i - 1} -> {i} ({target}): second shot rewinds clip time ({t0:.2f}s < {pt0 + prev['dur']:.2f}s)."
                    )
                eb, sb = _end_box(prev), _start_box(sh)
                if eb and sb:
                    h_ratio = sb[2] / max(eb[2], 1.0)
                    pos_shift = math.hypot(sb[0] - eb[0], sb[1] - eb[1]) / max(eb[2], 1.0)
                    continuous = abs(h_ratio - 1.0) <= 0.025 and pos_shift <= 0.025
                    decisive_cut = h_ratio <= 0.85 or h_ratio >= 1.15
                    if not (continuous or decisive_cut):
                        errors.append(
                            f"shots {i - 1} -> {i} ({target}): same-scene jump-back! Crop ratio={h_ratio:.3f}, "
                            f"shift={pos_shift:.3f}. Make continuous (freeze frame 0 + matching crop) or cut >= 15% tighter/wider."
                        )
                elif prev.get("box") != sh.get("box"):
                    errors.append(f"shots {i - 1} -> {i} ({target}): mismatched crop boxes on consecutive same-scene shots.")

    if snap_count > 1:
        warnings.append(f"Piece uses {snap_count} snap zooms (more than one snap per short weakens the effect).")

    return {"errors": errors, "warnings": warnings, "total_dur": total_dur, "shots": shots}


def crop_9x16(img: np.ndarray, cx: float, cy: float, h_src: float) -> np.ndarray:
    """Extract a 9:16 window of height `h_src` centered at `(cx, cy)` and resize to 1080x1920."""
    ih, iw = img.shape[:2]
    h_src = min(float(ih), max(120.0, float(h_src)))
    w_src = h_src * (W / float(H))
    if w_src > iw:
        w_src = float(iw)
        h_src = w_src * (H / float(W))
    x0 = min(max(0.0, cx - w_src / 2.0), iw - w_src)
    y0 = min(max(0.0, cy - h_src / 2.0), ih - h_src)
    ix0, iy0 = int(round(x0)), int(round(y0))
    ix1, iy1 = min(iw, max(ix0 + 2, int(round(x0 + w_src)))), min(ih, max(iy0 + 2, int(round(y0 + h_src))))
    patch = Image.fromarray(img[iy0:iy1, ix0:ix1])
    return np.asarray(patch.resize((W, H), Image.Resampling.BICUBIC), dtype=np.uint8)


def render_card_fit(src_img: np.ndarray, zoom_scale: float = 1.0) -> np.ndarray:
    """Frame an uncropped graph, meme, or screenshot inside the 9:16 safe middle band (`y = 356..1260`)."""
    ih, iw = src_img.shape[:2]
    avail_w = (W - 112) * zoom_scale
    avail_h = 880.0 * zoom_scale
    scale = min(avail_w / float(iw), avail_h / float(ih))
    tw = max(4, int(round(iw * scale)))
    th = max(4, int(round(ih * scale)))
    canvas = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(canvas)
    pad = 16
    cx, cy = W // 2, 808
    bx0, by0 = cx - tw // 2 - pad, cy - th // 2 - pad
    bx1, by1 = cx + tw // 2 + pad, cy + th // 2 + pad
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=(244, 242, 236), outline=LINE, width=2)
    art = Image.fromarray(src_img).resize((tw, th), Image.Resampling.LANCZOS)
    canvas.paste(art, (cx - tw // 2, cy - th // 2))
    return np.asarray(canvas, dtype=np.uint8)


def render_shot_window(src_img: np.ndarray, sh: dict, local_t: float, fps: int) -> np.ndarray:
    ih, iw = src_img.shape[:2]
    fit_mode = sh.get("fit") in ("card", "contain", True)
    if fit_mode and not sh.get("snap"):
        u = _ease(local_t / max(sh["dur"], 1e-3))
        return render_card_fit(src_img, zoom_scale=1.0 + 0.03 * u)

    default_h = float(ih) if (iw / float(ih) >= W / float(H)) else float(iw) * (H / float(W))
    b0 = sh["box"][0] if sh.get("box") else [iw / 2.0, ih / 2.0, default_h]
    b1 = sh["box"][1] if sh.get("box") else [iw / 2.0, ih / 2.0, default_h * 0.96]

    if not sh.get("snap"):
        u = _ease(local_t / max(sh["dur"], 1e-3))
        cx = b0[0] + (b1[0] - b0[0]) * u
        cy = b0[1] + (b1[1] - b0[1]) * u
        hh = b0[2] + (b1[2] - b0[2]) * u
        return crop_9x16(src_img, cx, cy, hh)

    snap_at = float(sh.get("snap_at", 0.35))
    snap_dur = SNAP_FRAMES / float(fps)
    sx, sy, sh_h = (float(x) for x in sh["snap"])
    if local_t < snap_at:
        u = _ease(local_t / max(snap_at, 1e-3))
        if fit_mode:
            return render_card_fit(src_img, zoom_scale=1.0 + 0.02 * u)
        return crop_9x16(src_img, b0[0] + (b1[0] - b0[0]) * u * 0.3, b0[1] + (b1[1] - b0[1]) * u * 0.3, b0[2])
    if local_t < snap_at + snap_dur:
        # 12 motion-blur sub-windows across the frame's shutter interval (`GOTCHAS.md`)
        acc = np.zeros((H, W, 3), dtype=np.float32)
        t_start = local_t
        dt = (1.0 / float(fps)) / SNAP_BLUR
        start_cx = (iw / 2.0) if fit_mode else (b0[0] + (b1[0] - b0[0]) * 0.3)
        start_cy = (ih / 2.0) if fit_mode else (b0[1] + (b1[1] - b0[1]) * 0.3)
        start_h = default_h if fit_mode else b0[2]
        for k in range(SNAP_BLUR):
            sub_u = _ease_out(((t_start + k * dt) - snap_at) / max(snap_dur, 1e-4))
            cx = start_cx + (sx - start_cx) * sub_u
            cy = start_cy + (sy - start_cy) * sub_u
            hh = start_h + (sh_h - start_h) * sub_u
            acc += crop_9x16(src_img, cx, cy, hh)
        return np.clip(acc / SNAP_BLUR, 0, 255).astype(np.uint8)

    rem = max(sh["dur"] - (snap_at + snap_dur), 1e-3)
    u2 = _ease_out((local_t - (snap_at + snap_dur)) / rem)
    return crop_9x16(src_img, sx, sy, sh_h * (1.0 - SNAP_PUSH * u2))


def draw_spotlight_frame(sh: dict, local_t: float) -> np.ndarray:
    """Tufte micro-to-macro spotlight card: show overview rows, then expand `focus_row` to 46px/34px."""
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    rows = sh.get("rows", [])
    focus = int(sh.get("focus_row", 0))
    reveal_end = min(sh["dur"] * 0.45, 1.4)
    f_num = _font(FONT_MONO, 22)
    f_row_t = _font(FONT_SANS, 34)
    f_row_b = _font(FONT_SANS, 25)

    y = 410
    for idx, r in enumerate(rows):
        appear_t = idx * (reveal_end / max(1, len(rows)))
        if local_t < appear_t:
            continue
        d.rounded_rectangle([X0, y, X1, y + 150], radius=12, fill=INK_CARD, outline=LINE, width=2)
        d.text((X0 + 24, y + 24), f"{idx + 1:02d}", font=f_num, fill=ACCENT)
        d.text((X0 + 84, y + 20), r.get("title", ""), font=f_row_t, fill=CREAM)
        d.text((X0 + 84, y + 72), r.get("detail", ""), font=f_row_b, fill=STONE)
        y += 174

    # Expand spotlight card cleanly below or over the stack after `reveal_end`
    if rows and local_t >= reveal_end:
        u = _ease_out((local_t - reveal_end) / 0.35)
        hero = rows[min(focus, len(rows) - 1)]
        pad = int((1.0 - u) * 28)
        hy0, hy1 = 520 + pad, 1140 - pad
        d.rounded_rectangle([X0, hy0, X1, hy1], radius=16, fill=(26, 26, 24), outline=ACCENT, width=3)
        d.text((X0 + 36, hy0 + 36), f"STEP {focus + 1:02d}  /  SPOTLIGHT", font=_font(FONT_MONO, 22), fill=ACCENT)
        ty = hy0 + 92
        for ln in wrap_lines(hero.get("title", ""), _font(FONT_SANS, 48), MAX_W - 72):
            d.text((X0 + 36, ty), ln, font=_font(FONT_SANS, 48), fill=PAPER)
            ty += 58
        ty += 18
        for ln in wrap_lines(hero.get("detail", ""), _font(FONT_SERIF, 36), MAX_W - 72):
            d.text((X0 + 36, ty), ln, font=_font(FONT_SERIF, 36), fill=STONE)
            ty += 48
    return np.asarray(im, dtype=np.uint8)


def draw_closing_card(spec: dict, sh: dict, local_t: float) -> np.ndarray:
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    kicker = sh.get("kicker") or spec.get("series") or "QUICK HITS"
    heading = sh.get("heading") or spec.get("author") or "Dave Goldblatt"
    lines = sh.get("lines") or []
    footer = sh.get("footer") or spec.get("url") or ""

    d.rectangle([X0, 470, X0 + 96, 478], fill=ACCENT)
    d.text((X0, 506), kicker.upper(), font=_font(FONT_MONO, 24), fill=SMOKE)
    hy = 560
    for ln in wrap_lines(heading, _font(FONT_SANS, 92), MAX_W):
        d.text((X0, hy), ln, font=_font(FONT_SANS, 92), fill=CREAM)
        hy += 102

    hy += 36
    u = _ease_out(local_t / 0.45)
    rise = int((1.0 - u) * 14)
    for idx, ln_txt in enumerate(lines[:2]):
        col = STONE if idx == 0 else CREAM
        for ln in wrap_lines(ln_txt, _font(FONT_SERIF, 46), MAX_W):
            d.text((X0, hy + rise), ln, font=_font(FONT_SERIF, 46), fill=col)
            hy += 58
        hy += 16

    if footer:
        d.line([(X0, H - 520), (X1, H - 520)], fill=LINE, width=2)
        d.text((X0, H - 492), footer, font=_font(FONT_MONO, 24), fill=CREAM)
    return np.asarray(im, dtype=np.uint8)


def apply_overlays(frame: np.ndarray, spec: dict, shots: list[dict], cur_shot: dict, t: float) -> np.ndarray:
    kind, _, _ = parse_src(cur_shot["src"])
    if kind == "card":
        return frame

    skip_shade = (kind == "spotlight") or (cur_shot.get("fit") in ("card", "contain", True) and not cur_shot.get("snap"))
    shaded = np.clip(frame.astype(np.float32) * SHADE_MULT, 0, 255).astype(np.uint8) if not skip_shade else frame.copy()
    im = Image.fromarray(shaded)
    d = ImageDraw.Draw(im)

    # Top-left series / shot label
    series = spec.get("series", "")
    if series:
        d.text((X0, TOP_Y), series.upper(), font=_font(FONT_MONO, 20), fill=CREAM)
    if cur_shot.get("label"):
        d.rounded_rectangle([X0, TOP_Y + 38, X0 + int(_font(FONT_MONO, 20).getlength(cur_shot["label"].upper())) + 28, TOP_Y + 76],
                            radius=6, fill=(16, 16, 15), outline=LINE, width=1)
        d.text((X0 + 14, TOP_Y + 45), cur_shot["label"].upper(), font=_font(FONT_MONO, 20), fill=STONE)
    if cur_shot.get("provenance"):
        prov = cur_shot["provenance"].upper()
        pw = int(_font(FONT_MONO, 16).getlength(prov))
        d.text((X1 - pw, TOP_Y + 4), prov, font=_font(FONT_MONO, 16), fill=SMOKE)

    # Opening title on frame 1 (within safe zone, above BOT_Y)
    title_end = float(spec.get("title_seconds") or shots[0]["end"])
    if t < title_end - 0.04 and spec.get("title"):
        f_h1 = _font(FONT_SANS, 90)
        f_h2 = _font(FONT_SANS, 62)
        h1_lines = wrap_lines(spec["title"], f_h1, MAX_W)
        h2_lines = wrap_lines(spec["title_2"], f_h2, MAX_W) if spec.get("title_2") else []
        block_h = len(h1_lines) * 98 + (len(h2_lines) * 70 + 16 if h2_lines else 0)
        y_top = BOT_Y - block_h

        chips = spec.get("chips") or []
        if chips:
            cx = X0
            f_ch = _font(FONT_MONO, 20)
            for ch in chips:
                cw = int(f_ch.getlength(ch.upper())) + 28
                d.rounded_rectangle([cx, y_top - 56, cx + cw, y_top - 16], radius=6, fill=(14, 14, 13), outline=SMOKE, width=1)
                d.text((cx + 14, y_top - 48), ch.upper(), font=f_ch, fill=CREAM)
                cx += cw + 12
        else:
            d.rectangle([X0, y_top - 28, X0 + 96, y_top - 20], fill=ACCENT)

        cy = y_top
        for ln in h1_lines:
            d.text((X0, cy), ln, font=f_h1, fill=PAPER)
            cy += 98
        cy += 12
        for ln in h2_lines:
            d.text((X0, cy), ln, font=f_h2, fill=STONE)
            cy += 70
        return np.asarray(im, dtype=np.uint8)

    # Running captions, clamped >= 0.36s before shot cuts so linger never bleeds across cuts
    cut_ends = [s["end"] for s in shots]
    f_cap = _font(FONT_SANS, 74)
    word_mode = spec.get("caption_mode") == "words"
    for cap in spec.get("captions", []):
        c0 = float(cap["from"])
        raw_end = float(cap["to"])
        # Clamp linger so caption disappears before any cut boundary right after `raw_end`
        near_cuts = [ce for ce in cut_ends if raw_end - 0.05 <= ce <= raw_end + PRE_CUT_CLEARANCE]
        vis_end = min(raw_end + CAPTION_LINGER, min(near_cuts) - 0.04) if near_cuts else (raw_end + CAPTION_LINGER)
        if c0 <= t < vis_end:
            words = cap["text"].replace("|", " ").split()
            if word_mode and len(words) > 1:
                span = max(0.15, raw_end - c0)
                k_active = min(len(words) - 1, int(((t - c0) / span) * len(words)))
                shown_words = words[: k_active + 1]
                lines = wrap_lines(" ".join(shown_words), f_cap, MAX_W)
                cy = BOT_Y - len(lines) * 92
                w_seen = 0
                for ln in lines:
                    lx = float(X0)
                    for w_tok in ln.split():
                        col = PAPER if w_seen == k_active else STONE
                        d.text((lx, cy), w_tok, font=f_cap, fill=col)
                        lx += f_cap.getlength(w_tok + " ")
                        w_seen += 1
                    cy += 92
            else:
                lines = wrap_lines(cap["text"], f_cap, MAX_W)
                cy = BOT_Y - len(lines) * 92
                for ln in lines:
                    d.text((X0, cy), ln, font=f_cap, fill=PAPER)
                    cy += 92
            break

    return np.asarray(im, dtype=np.uint8)


class _ClipReader:
    def __init__(self, path: str):
        _, self.w, self.h, _ = probe_clip_fps_and_size(path)
        raw = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=True,
        ).stdout
        self.frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, self.h, self.w, 3)
        self.fps, _, _, _ = probe_clip_fps_and_size(path)

    def at(self, sec: float) -> np.ndarray:
        idx = min(len(self.frames) - 1, max(0, int(round(sec * self.fps))))
        return self.frames[idx]


def build_audio_track(spec: dict, spec_dir: str, shots: list[dict], total_dur: float, smap: dict | None) -> np.ndarray:
    n_total = int(round(total_dur * SR))
    mix = np.zeros((n_total, 2), dtype=np.float64)

    if spec.get("song"):
        song_p = resolve_path(spec_dir, spec["song"])
        raw = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-i", song_p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=True,
        ).stdout
        song = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
        origin = float(smap.get("_origin", 0.0)) if smap else float(spec.get("song_from", 0.0))
        s0 = int(round(origin * SR))
        seg = song[s0 : s0 + n_total]
        gain_db = float(spec.get("song_gain_db", 0.0))
        mix[: len(seg)] += seg * (10.0 ** (gain_db / 20.0))

    for sh in shots:
        kind, target, t0 = parse_src(sh["src"])
        if kind == "video" and sh.get("sound", False) and not sh.get("freeze", False):
            full_p = resolve_path(spec_dir, target)
            raw = subprocess.run(
                [
                    "ffmpeg", "-nostdin", "-v", "error", "-ss", str(t0), "-t", str(sh["dur"]),
                    "-i", full_p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-",
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
            ).stdout
            if raw:
                seg = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
                i0 = int(round(sh["start"] * SR))
                n_copy = min(len(seg), n_total - i0)
                if n_copy > 0:
                    # 10 ms de-click tapers on voice cuts
                    k = min(n_copy // 4, int(0.010 * SR))
                    if k > 0:
                        seg[:k] *= np.linspace(0.0, 1.0, k)[:, None]
                        seg[n_copy - k : n_copy] *= np.linspace(1.0, 0.0, k)[:, None]
                    mix[i0 : i0 + n_copy] += seg[:n_copy]

    return mix


def _render_single_short(spec: dict, spec_dir: str, fallback_name: str, stills_only: bool = False, audit_only: bool = False) -> tuple[int, str]:
    report = audit_short(spec, spec_dir)
    name = spec.get("name") or fallback_name

    for w in report["warnings"]:
        print("  warn:", w)
    for e in report["errors"]:
        print("  ERROR:", e)
    if report["errors"]:
        print(f"{name}: stopped on {len(report['errors'])} error(s).")
        return 1, ""
    if audit_only:
        print(f"{name}: audit clean ({report['total_dur']:.2f}s, {len(report['shots'])} shots).")
        return 0, ""

    shots, total_dur, smap = compute_shot_times(spec, spec_dir)

    # Auto-match FPS: if any video clip is ~24 fps, render at 24 fps so every 5th frame is never duplicated
    fps = int(spec["fps"]) if "fps" in spec else 30
    if "fps" not in spec:
        for sh in shots:
            kind, target, _ = parse_src(sh["src"])
            if kind == "video":
                cfps, _, _, _ = probe_clip_fps_and_size(resolve_path(spec_dir, target))
                if abs(cfps - 24.0) < 1.2:
                    fps = 24
                    break

    images_cache: dict[str, np.ndarray] = {}
    clips_cache: dict[str, _ClipReader] = {}
    scenes_cache: dict[str, object] = {}

    def frame_at(t: float) -> np.ndarray:
        cur = shots[-1]
        for s in shots:
            if s["start"] <= t < s["end"] or s is shots[-1]:
                cur = s
                break
        local_t = max(0.0, t - cur["start"])
        kind, target, src_t0 = parse_src(cur["src"])
        if kind == "card":
            raw = draw_closing_card(spec, cur, local_t)
        elif kind == "spotlight":
            raw = draw_spotlight_frame(cur, local_t)
        elif kind == "image":
            p = resolve_path(spec_dir, target)
            if p not in images_cache:
                images_cache[p] = np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8)
            raw = render_shot_window(images_cache[p], cur, local_t, fps)
        elif kind == "video":
            p = resolve_path(spec_dir, target)
            if p not in clips_cache:
                clips_cache[p] = _ClipReader(p)
            clip_t = src_t0 if cur.get("freeze") else (src_t0 + local_t)
            raw = render_shot_window(clips_cache[p].at(clip_t), cur, local_t, fps)
        elif kind == "scene":
            if target not in scenes_cache:
                f_nm, sc_nm = target.split(":")
                sc_inst = project.load(f_nm).scene(sc_nm)()
                # Strip 16:9 captions and HUD so only the clean world + lighting enter the 9:16 frame
                sc_inst._orig_dur = sc_inst.dur
                sc_inst.caps = []
                sc_inst.slug = ""
                sc_inst.gauge_on = False
                scenes_cache[target] = sc_inst
            sc_obj = scenes_cache[target]
            sc_t = src_t0 if cur.get("freeze") else min(sc_obj._orig_dur - 0.04, src_t0 + local_t)
            raw = render_shot_window(sc_obj.frame(max(0.0, sc_t)), cur, local_t, fps)
        else:
            raw = np.zeros((H, W, 3), dtype=np.uint8)
        return apply_overlays(raw, spec, shots, cur, t)

    out_dir = resolve_path(spec_dir, spec.get("out_dir", "out"))
    os.makedirs(out_dir, exist_ok=True)

    # Always write check sheet (first + last frame of each shot, plus pre/mid/post frames on snap zooms)
    sample_times: list[tuple[str, float]] = []
    for idx, sh in enumerate(shots):
        sample_times.append((f"s{idx + 1} start", sh["start"] + 0.05))
        if sh.get("snap"):
            sa = sh["start"] + float(sh.get("snap_at", 0.35))
            sample_times.append((f"s{idx + 1} pre-snap", max(sh["start"], sa - 1.0 / fps)))
            sample_times.append((f"s{idx + 1} mid-snap", sa + 2.0 / fps))
            sample_times.append((f"s{idx + 1} post-snap", min(sh["end"] - 0.04, sa + 5.0 / fps)))
        sample_times.append((f"s{idx + 1} end", max(sh["start"], sh["end"] - 0.08)))

    cols = 4
    rows_n = (len(sample_times) + cols - 1) // cols
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw, rows_n * th), (12, 12, 12))
    sd = ImageDraw.Draw(sheet)
    for i, (lbl, ts) in enumerate(sample_times):
        tile = Image.fromarray(frame_at(min(max(0.0, ts), max(0.0, total_dur - 0.04)))).resize((tw, th), Image.Resampling.LANCZOS)
        ox, oy = (i % cols) * tw, (i // cols) * th
        sheet.paste(tile, (ox, oy))
        sd.rectangle([ox + 6, oy + th - 28, ox + 170, oy + th - 6], fill=(0, 0, 0))
        sd.text((ox + 10, oy + th - 25), f"{lbl} ({ts:.2f}s)", font=_font(FONT_MONO, 13), fill=(255, 235, 90))
    sheet_path = os.path.join(out_dir, f"{name}_sheet.jpg")
    sheet.save(sheet_path, quality=85)
    print(f"sheet -> {os.path.relpath(sheet_path, ROOT)}")
    if stills_only:
        return 0, ""

    n_frames = int(round(total_dur * fps))
    mp4_path = os.path.join(out_dir, f"{name}.mp4")
    json_path = os.path.join(out_dir, f"{name}.json")
    part_vid = os.path.join(out_dir, f"{name}.video.part.mp4")
    part_out = os.path.join(out_dir, f"{name}.part.mp4")

    enc = subprocess.Popen(
        [
            "ffmpeg", "-nostdin", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
            "-an", "-vf", "format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-b:v", "12M", "-maxrate", "16M", "-bufsize", "24M",
            "-movflags", "+faststart", part_vid,
        ],
        stdin=subprocess.PIPE,
    )
    assert enc.stdin is not None
    for i in range(n_frames):
        enc.stdin.write(frame_at(i / float(fps)).tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit(f"{name}: video encoder failed.")

    audio = build_audio_track(spec, spec_dir, shots, total_dur, smap)
    has_audio = float(np.abs(audio).max()) > 1e-5
    with tempfile.TemporaryDirectory() as tmp:
        wav_p = os.path.join(tmp, "raw.wav")
        import wave
        pcm = (np.clip(audio / max(1.0, float(np.abs(audio).max()) * 1.05), -1.0, 1.0) * 32767.0).astype(np.int16)
        with wave.open(wav_p, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())

        target_lufs = float(spec.get("lufs", TARGET_LUFS))
        af = "anull"
        if has_audio:
            p1 = subprocess.run(
                [
                    "ffmpeg", "-nostdin", "-hide_banner", "-i", wav_p,
                    "-af", f"loudnorm=I={target_lufs}:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-",
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
            )
            m = re.search(r"\{[\s\S]*?\}", p1.stderr[-1500:])
            if m:
                st = json.loads(m.group(0))
                af = (
                    f"loudnorm=I={target_lufs}:TP=-1.0:LRA=11:linear=true:"
                    f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
                    f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
                    f"offset={st['target_offset']},alimiter=limit=0.8913:level=disabled"
                )
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-y", "-loglevel", "error",
                "-i", part_vid, "-i", wav_p,
                "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", af, "-c:a", "aac", "-b:a", "256k", "-ar", str(SR),
                "-shortest", "-movflags", "+faststart", part_out,
            ],
            stdin=subprocess.DEVNULL,
            check=True,
        )

    os.remove(part_vid)
    os.replace(part_out, mp4_path)
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump({"name": name, "fps": fps, "duration": total_dur, "shots": shots}, fh, indent=2)
    print(f"video -> {os.path.relpath(mp4_path, ROOT)} ({total_dur:.2f}s @ {fps} fps)")
    return 0, mp4_path


def render_short(spec_path: str, stills_only: bool = False, audit_only: bool = False) -> int:
    spec_abs = os.path.abspath(spec_path)
    spec_dir = os.path.dirname(spec_abs)
    with open(spec_abs, encoding="utf-8") as fh:
        raw = json.load(fh)
    fallback = os.path.splitext(os.path.basename(spec_abs))[0]

    # Single 9:16 short spec
    if isinstance(raw, dict) and "variants" not in raw:
        rc, _ = _render_single_short(raw, spec_dir, fallback, stills_only=stills_only, audit_only=audit_only)
        return rc

    # 10-variant escalating-variance 9:16 tournament (`{"defaults": {...}, "variants": [...]}` or `[...]`)
    defaults = raw.get("defaults", {}) if isinstance(raw, dict) else {}
    title = (raw.get("title") if isinstance(raw, dict) else None) or f"{fallback} - 10 Increasing-Variance Shorts"
    entries = raw["variants"] if isinstance(raw, dict) else raw
    if not isinstance(entries, list) or not entries:
        raise SystemExit(f"{spec_path}: `variants` must be a non-empty list of short specs.")

    if len(entries) != 10:
        print(f"  warn: Expected 10 escalating-variance short versions (v01..v10), found {len(entries)}.")
    ranks = [v.get("variance") for v in entries]
    if ranks != list(range(1, len(entries) + 1)):
        print(f"  ERROR: short variants must carry strictly increasing variance = 1..{len(entries)} (got {ranks}).")
        return 1

    from .variants import tier_for_variance
    from tools import build_review_page

    review_items: list[dict] = []
    for idx, entry in enumerate(entries):
        merged = {**defaults, **entry}
        merged.setdefault("out_dir", os.path.join("out", "variants"))
        v_name = merged.get("name") or f"v{idx + 1:02d}"
        merged["name"] = v_name
        rc, mp4_path = _render_single_short(merged, spec_dir, v_name, stills_only=stills_only, audit_only=audit_only)
        if rc != 0:
            return rc
        if mp4_path:
            v_rank = int(merged.get("variance", idx + 1))
            review_items.append({
                "group": tier_for_variance(v_rank),
                "label": f"{v_name.upper()} - {merged.get('title', '')[:44]}",
                "path": mp4_path,
                "variance": v_rank,
                "note": str(merged.get("pitch", "") or ""),
                "stealable": str(merged.get("stealable", "") or ""),
                "wide": False,
            })

    if review_items and not audit_only and not stills_only:
        out_dir = os.path.dirname(review_items[0]["path"])
        html_path = os.path.join(out_dir, "REVIEW-variants.html")
        with open(os.path.join(out_dir, "manifest.json"), "w") as fh:
            json.dump(review_items, fh, indent=2)
        with open(html_path, "w") as fh:
            fh.write(build_review_page.build_html(review_items, title, html_path))
        print(f"review -> {os.path.relpath(html_path, ROOT)}")
        print("Stage 1 complete: show REVIEW-variants.html to Dave so he picks the base winner and favorite parts to steal.")
    return 0
