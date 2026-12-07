"""Build beat-synced stem+foley beds, native 1080x1920 `V04` kinetic-poster clips, and `short.json` specs
for the 3 pilot 9:16 vertical shorts (`shorts/prayer_01`, `shorts/prayer_02`, `shorts/prayer_03`).

Every visual element on the 1080x1920 plates stays strictly inside `x = 64..924, y = 366..965` so:
  - Right-rail platform icons (`x > 924`), top chrome (`y < 350`), and lower title/captions (`y > 1010`)
    never collide with the poster graphics.
  - Every essay caption uses Dave Goldblatt's exact words from "The AI Skeptic's Prayer".
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import wave
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'films', 'prayer'))

from essayfilm import foley
from essayfilm.engine import eo, eio, back, seg, lerp, cl
from essayfilm.mix import SR, stems, gain as db_gain
from essayfilm.editorial import SAFE_STAGE_9X16
from poster import (
    BONE, BONE_DIM, JET, JET_CARD, VERM, EMER, STONE, STONE_DARK,
    RULE_LIGHT, RULE_DARK, rgba, draw_str, draw_block, draw_neq, draw_check,
)

SW, SH, FPS = 1080, 1920, 30
CFM_DIR = os.path.join(ROOT, 'films', 'aeon', 'music', 'Curious_Forward_Motion')
MAP_IN = os.path.join(ROOT, 'work', 'shorts_audio', 'cfm.map.json')
PLATES_DIR = os.path.join(ROOT, 'work', 'shorts_plates')
AUDIO_DIR = os.path.join(ROOT, 'work', 'shorts_audio')
STEM_LS = 0.8494


def aa_vert(im: Image.Image, fn, scale: int = 2) -> None:
    big = Image.new('RGBA', (SW * scale, SH * scale), (0, 0, 0, 0))
    fn(ImageDraw.Draw(big, 'RGBA'), scale)
    im.alpha_composite(big.resize((SW, SH), Image.Resampling.LANCZOS))


def write_wav(path: str, st: np.ndarray) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pk = float(np.abs(st).max())
    if pk > 0.92:
        st = st * (0.92 / pk)
    pcm = (np.clip(st, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def build_music_and_map() -> tuple[np.ndarray, dict]:
    """Build a 10-bar progressive stem bed (`4.317..21.448s` + `94.990..99.521s` real ending chord)
    following `docs/MUSIC_AND_SUNO.md` §1: beat-1 riff+drums, progressive layers every 2 bars,
    1-beat silence drop before the closing card, and natural final-chord decay (< -50 dBFS at EOF).
    """
    m = json.load(open(MAP_IN, encoding='utf-8'))
    bars = m['bars']
    beats = m['beats']

    # Slice A: bars[2]..bars[10] (8 bars of main groove), Slice B: bars[46]..99.521s (real final chord)
    a0, a1 = bars[2], bars[10]      # 4.317 .. 21.448 (17.131 s)
    b0, b1 = bars[46], 99.65        # 94.990 .. 99.650 (4.660 s -> total 21.79 s)

    # Progressive 2-bar stem build across Slice A
    s_dk = stems(CFM_DIR, ('Drums', 'Keyboard')) * STEM_LS
    s_dkb = stems(CFM_DIR, ('Drums', 'Keyboard', 'Bass')) * STEM_LS
    s_dkbg = stems(CFM_DIR, ('Drums', 'Keyboard', 'Bass', 'Guitar')) * STEM_LS
    s_full = stems(CFM_DIR, ('Drums', 'Keyboard', 'Bass', 'Guitar', 'Percussion', 'Synth')) * STEM_LS

    n_a = int(round((a1 - a0) * SR))
    ia0 = int(round(a0 * SR))
    part_a = np.zeros((n_a, 2), dtype=np.float64)

    seg_bars = [bars[2], bars[4], bars[6], bars[8], bars[10]]
    layers = [s_dk, s_dkb, s_dkbg, s_full]
    xf = int(0.025 * SR)
    for idx, src in enumerate(layers):
        s_start = int(round((seg_bars[idx] - a0) * SR))
        s_end = min(n_a, int(round((seg_bars[idx + 1] - a0) * SR)))
        chunk = src[ia0 + s_start : ia0 + s_end].copy()
        if idx > 0 and len(chunk) > xf:
            chunk[:xf] *= np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
            part_a[s_start - xf : s_start] *= np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
        part_a[s_start : s_start + len(chunk)] += chunk

    # 1-beat silence drop right before the closing card (`MUSIC_AND_SUNO.md` §1)
    one_beat_s = 0.48
    drop_0 = max(0, n_a - int(one_beat_s * SR))
    fade_dn = int(0.035 * SR)
    part_a[drop_0 : drop_0 + fade_dn] *= np.linspace(1.0, 0.0, fade_dn)[:, None]
    part_a[drop_0 + fade_dn :] = 0.0

    # Slice B: real ending bar + decisive final hit on beat 1 (`97.004s`) with natural decay
    ib0, ib1 = int(round(b0 * SR)), min(len(s_full), int(round(b1 * SR)))
    part_b = s_full[ib0:ib1].copy()
    fi = int(0.018 * SR)
    part_b[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    # Gentle safety taper on last 120ms (already -54 dBFS)
    fo = int(0.12 * SR)
    part_b[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    bed = np.vstack([part_a, part_b]) * db_gain(-1.5)

    # Build shifted beat/bar map matching `bed`
    dur_a = n_a / float(SR)
    out_beats = [round(bt - a0, 4) for bt in beats if a0 - 0.02 <= bt < a1 - 0.02]
    out_beats += [round(dur_a + (bt - b0), 4) for bt in beats if b0 - 0.02 <= bt <= b1]
    out_bars = [round(br - a0, 4) for br in bars if a0 - 0.02 <= br < a1 - 0.02]
    out_bars += [round(dur_a + (br - b0), 4) for br in bars if b0 - 0.02 <= br <= b1]

    smap = {
        '_origin': 0.0,
        'bpm': 119.2,
        'beats_per_bar': 4,
        'duration': round(len(bed) / float(SR), 4),
        'beats': out_beats,
        'bars': out_bars,
    }
    return bed, smap


def add_foley_events(bed: np.ndarray, events: list[tuple[float, str, float]], seed_base: int) -> np.ndarray:
    out = bed.copy()
    for idx, (t_sec, nm, vol) in enumerate(events):
        x = foley.one(nm, {'vol': vol}, seed_base + idx).astype(np.float64) * 1.35
        i0 = int(max(0.0, t_sec) * SR)
        n_copy = min(len(x), len(out) - i0)
        if n_copy > 0:
            pan = ((idx % 3) - 1) * 0.12
            out[i0 : i0 + n_copy, 0] += x[:n_copy] * (1.0 - pan)
            out[i0 : i0 + n_copy, 1] += x[:n_copy] * (1.0 + pan)
    return out


def encode_plate_mp4(name: str, dur: float, paint_fn) -> str:
    os.makedirs(PLATES_DIR, exist_ok=True)
    out_p = os.path.join(PLATES_DIR, f'{name}.mp4')
    n_frames = max(2, int(math.ceil((dur + 0.25) * FPS)))
    enc = subprocess.Popen(
        [
            'ffmpeg', '-nostdin', '-y', '-loglevel', 'error',
            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{SW}x{SH}', '-r', str(FPS), '-i', '-',
            '-an', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
            out_p,
        ],
        stdin=subprocess.PIPE,
    )
    assert enc.stdin is not None
    for i in range(n_frames):
        t = i / float(FPS)
        im = Image.new('RGBA', (SW, SH), (8, 8, 9, 255))
        d = ImageDraw.Draw(im, 'RGBA')
        paint_fn(im, d, t)
        enc.stdin.write(np.asarray(im.convert('RGB'), dtype=np.uint8).tobytes())
    enc.stdin.close()
    if enc.wait() != 0:
        raise RuntimeError(f'Failed encoding {out_p}')
    return out_p


def _poster_card_box(im: Image.Image, d: ImageDraw.ImageDraw, bg_col=BONE, cite: str = '') -> tuple[int, int, int, int]:
    """Draw a clean poster stage strictly inside `SAFE_STAGE_9X16` (`x = 64..924, y = 376..956`) with zero meta badges."""
    x0, y0, x1, y1 = SAFE_STAGE_9X16
    d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=rgba(bg_col, 255))
    dark = (bg_col[0] + bg_col[1] + bg_col[2]) < 360
    if cite:
        rule = RULE_DARK if dark else RULE_LIGHT
        d.line([(x0 + 28, y1 - 42), (x1 - 28, y1 - 42)], fill=rgba(rule, 255), width=1)
        c_col = JET if bg_col == VERM else (STONE_DARK if dark else STONE)
        draw_str(im, x0 + 28, y1 - 30, cite, 'mono', 14, fill=c_col)
    return x0, y0 + 24, x1, y1 - (46 if cite else 16)


def font_len_mono(txt: str) -> float:
    from poster import measure_str
    return measure_str(txt, 'mono_b', 17)


# ==============================================================================
# Plates for `prayer_01` (Stanza I: Math & Lean)
# ==============================================================================

def build_plates_01(b1_t: float) -> None:
    # Shot 1+2 continuous (`bars: 3`, `0..6.5s`): Calm Riemann monolith -> at `b1_t`, Lean 4 sweeps green & `THE BAR` ratchets!
    def p12(im, d, t):
        is_lean = (t >= b1_t)
        x0, yt, x1, y1 = _poster_card_box(
            im, d,
            cite='Alpoge & Claude / Lean FRO • Nov 2026 • lean-lang.org',
        )
        d.rectangle([x0 + 32, yt + 36, x0 + 575, y1 - 32], fill=rgba(JET, 255))
        draw_str(im, x0 + 58, yt + 68, 'Re(s) = 1/2', 'mono_b', 22, fill=EMER)
        draw_str(im, x0 + 58, yt + 124, '17,000,000', 'disp', 92, fill=BONE)
        draw_str(im, x0 + 58, yt + 236, 'LINES', 'mono_b', 22, fill=STONE_DARK)

        u_sw = eo(seg(t, b1_t + 0.08, b1_t + 0.65), 3) if is_lean else 0.0
        u_rt = back(seg(t, b1_t + 0.72, b1_t + 1.05), 1.35) if is_lean else 0.0
        if u_sw > 0.01:
            d.rectangle([x0 + 32, yt + 36, x0 + 32 + int(543 * u_sw), y1 - 32], fill=rgba(EMER, 255))
        if u_sw > 0.45:
            draw_str(im, x0 + 58, yt + 72, 'Lean 4  •  Mathlib', 'mono_b', 20, fill=BONE)
            draw_str(im, x0 + 58, yt + 124, 'LEAN 4', 'disp', 108, fill=BONE)
            draw_str(im, x0 + 58, yt + 254, '0 SORRIES', 'disp', 72, fill=BONE)
            aa_vert(im, lambda da, sc: draw_check(da, (x0 + 505) * sc, (yt + 185) * sc, r=32 * sc, stroke=11 * sc, fill=BONE))

        gx = x0 + 625
        if u_rt > 0.1:
            for yy in range(yt + 28, y1 - 28, 20):
                d.line([(gx, yy), (gx, yy + 10)], fill=rgba(RULE_LIGHT, 220), width=3)
        bx = int(lerp(gx, x0 + 735, u_rt))
        d.rectangle([bx - 5, yt + 24, bx + 5, y1 - 24], fill=rgba(VERM, 255))

    # Shot 2 (`4.4s`): Decisive cut to JET visual symbol card (`✓ != ?`)
    def p3(im, d, t):
        x0, yt, x1, y1 = _poster_card_box(im, d, bg_col=JET, cite='Mirzadeh et al., GSM-Symbolic • Apple ML, Oct 2024')
        cy = (yt + y1) // 2
        def _sym(da, sc):
            c1 = (x0 + 205) * sc
            da.ellipse([c1 - 125 * sc, (cy - 125) * sc, c1 + 125 * sc, (cy + 125) * sc], fill=rgba(EMER, 255))
            draw_check(da, c1, cy * sc, r=56 * sc, stroke=16 * sc, fill=BONE)
            if t >= 0.20:
                draw_neq(da, ((x0 + x1) // 2) * sc, cy * sc, w=68 * sc, gap=14 * sc, stroke=12 * sc, fill=VERM)
            if t >= 0.36:
                c2 = (x1 - 205) * sc
                for deg in range(0, 360, 24):
                    da.arc([c2 - 125 * sc, (cy - 125) * sc, c2 + 125 * sc, (cy + 125) * sc],
                           start=deg, end=deg + 13, fill=rgba(BONE, 255), width=9 * sc)
        aa_vert(im, _sym)
        if t >= 0.42:
            draw_str(im, x1 - 205, cy - 68, '?', 'disp', 124, fill=VERM, anchor='tc')

    encode_plate_mp4('p01_s12', 6.8, p12)
    encode_plate_mp4('p01_s3', 4.6, p3)


# ==============================================================================
# Plates for `prayer_02` (Stanza II: Software `2% -> 97%` Overflow & Linux)
# ==============================================================================

def build_plates_02(b1_t: float) -> None:
    # Shot 1+2 continuous (`bars: 3`, `0..6.5s`): Calm `2.0%` chart -> at `b1_t`, `97.0%` surges & `50%` flees past `100%`!
    def p12(im, d, t):
        is_surge = (t >= b1_t)
        x0, yt, x1, y1 = _poster_card_box(
            im, d,
            cite='Jimenez et al., SWE-bench • Princeton / ICLR, Oct 2023 -> 2026 • swebench.com',
        )
        ax0, ax100 = x0 + 44, x0 + 610
        draw_str(im, ax0, yt + 18, 'SWE-bench (%)', 'mono_b', 20, fill=JET)
        u_surge = eio(seg(t, b1_t + 0.08, b1_t + 0.90)) if is_surge else 0.0
        u_flee = eo(seg(t, b1_t + 0.52, b1_t + 1.10), 3) if is_surge else 0.0
        if u_flee > 0.02:
            d.rectangle([ax100, yt + 72, x1 - 28, y1 - 58], fill=rgba(BONE_DIM, 255))
            draw_str(im, ax100 + 20, yt + 90, '>100%', 'mono_b', 18, fill=VERM)
        for p in (0, 50, 100):
            gx = int(ax0 + (ax100 - ax0) * (p / 100.0))
            d.line([(gx, yt + 72), (gx, y1 - 58)], fill=rgba(RULE_LIGHT, 255), width=2)
            draw_str(im, gx, y1 - 44, f'{p}%', 'mono_b', 18, fill=STONE, anchor='tc')
        pct = lerp(2.0, 97.0, u_surge)
        bw = max(22, int((ax100 - ax0) * (pct / 100.0)))
        d.rectangle([ax0, yt + 178, ax100, yt + 318], fill=rgba(BONE_DIM, 255))
        d.rectangle([ax0, yt + 178, ax0 + bw, yt + 318], fill=rgba(EMER if pct > 10 else JET, 255))
        if pct < 25:
            draw_str(im, ax0 + bw + 18, yt + 204, f'{pct:.1f}%', 'disp', 78, fill=JET)
        else:
            draw_str(im, ax0 + 24, yt + 204, f'{pct:04.1f}%', 'disp', 78, fill=BONE)
        bx = int(lerp(ax0 + 0.50 * (ax100 - ax0), x1 - 68, u_flee))
        d.rectangle([bx - 4, yt + 72, bx + 4, y1 - 54], fill=rgba(VERM, 255))
        d.rectangle([bx - 40, yt + 32, bx + 40, yt + 68], fill=rgba(VERM, 255))
        draw_str(im, bx, yt + 40, '???' if u_flee > 0.25 else '50%', 'mono_b', 18, fill=BONE, anchor='tc')

    # Shot 2 (`4.5s`): Decisive cut to JET 16-agent Linux kernel card
    def p3(im, d, t):
        x0, yt, x1, y1 = _poster_card_box(im, d, bg_col=JET, cite='Nicholas Carlini • Anthropic, Feb 2026 • anthropic.com/engineering')
        for k in range(16):
            cx = x0 + 30 + k * 50
            d.rectangle([cx, yt + 34, cx + 40, y1 - 34], outline=rgba(RULE_DARK, 255), width=2)
            tk = 0.04 + k * 0.045
            if t >= tk:
                uk = eo(seg(t, tk, tk + 0.22), 3)
                ch = int((y1 - yt - 68) * uk)
                d.rectangle([cx, y1 - 34 - ch, cx + 40, y1 - 34], fill=rgba(EMER, 255))
        if t >= 0.65:
            d.rectangle([x0 + 46, yt + 124, x1 - 46, yt + 248], fill=rgba(BONE, 255))
            draw_str(im, (x0 + x1) // 2, yt + 150, 'Linux 6.9  •  100,000 LoC', 'disp', 58, fill=JET, anchor='tc')
        if t >= 0.95:
            d.rectangle([x1 - 246, y1 - 156, x1 - 30, y1 - 34], fill=rgba(VERM, 255))
            draw_block(im, x1 - 228, y1 - 134, '*16-bit boot:\ngcc fallback', 'mono_b', 18, fill=BONE, max_w=190, lead=1.25)

    encode_plate_mp4('p02_s12', 6.8, p12)
    encode_plate_mp4('p02_s3', 4.6, p3)


# ==============================================================================
# Plates for `prayer_03` (Stanzas IV & VI: 1 Block Away, Neptune, IPO, Advisor)
# ==============================================================================

def build_plates_03() -> None:
    # Shot 1 (`4.5s`): 2-block street plan where AV stops 1 block early & footsteps sneak home!
    def p1(im, d, t):
        x0, yt, x1, y1 = _poster_card_box(im, d, cite='Waymo One • 15 U.S. Cities, 500K Rides/Wk, 2026 • waymo.com')
        d.rectangle([x0 + 30, yt + 88, x0 + 375, yt + 344], fill=rgba(JET, 255))
        d.rectangle([x0 + 475, yt + 88, x1 - 30, yt + 344], fill=rgba(JET, 255))
        # Red house icon above right block
        hx = x1 - 120
        d.polygon([(hx - 38, yt + 48), (hx, yt + 14), (hx + 38, yt + 48)], fill=rgba(VERM, 255))
        d.rectangle([hx - 26, yt + 48, hx + 26, yt + 80], fill=rgba(VERM, 255))
        for rx in range(x0 + 36, x1 - 48, 76):
            d.rectangle([rx, yt + 412, rx + 40, yt + 420], fill=rgba(RULE_LIGHT, 255))
        u_car = eio(seg(t, 0.0, 0.55))
        cx = int(lerp(x0 + 40, x0 + 250, u_car))
        d.rounded_rectangle([cx, yt + 376, cx + 128, yt + 444], radius=10, fill=rgba(EMER, 255))
        d.ellipse([cx + 18, yt + 436, cx + 42, yt + 460], fill=rgba(JET, 255))
        d.ellipse([cx + 84, yt + 436, cx + 108, yt + 460], fill=rgba(JET, 255))
        pts = [
            (x0 + 405, yt + 405), (x0 + 426, yt + 345), (x0 + 426, yt + 275),
            (x0 + 426, yt + 205), (x0 + 426, yt + 135), (x0 + 465, yt + 56),
            (x0 + 555, yt + 56), (x0 + 645, yt + 56),
        ]
        for k, (px, py) in enumerate(pts):
            if t >= 0.45 + k * 0.14:
                d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=rgba(VERM, 255))

    # Shot 2 (`4.5s`): `500,000 / wk` vs `-214 C` ringed planet
    def p2(im, d, t):
        x0, yt, x1, y1 = _poster_card_box(im, d, cite='Waymo Commercial Fleet Milestone • TechCrunch, 2026 • waymo.com')
        d.rectangle([x0 + 30, yt + 26, x1 - 30, yt + 208], fill=rgba(EMER, 255))
        draw_str(im, x0 + 58, yt + 54, '500,000 / wk', 'disp', 96, fill=BONE)
        u_n = eo(seg(t, 0.18, 0.55), 3)
        if u_n > 0.05:
            d.rectangle([x0 + 30, yt + 232, x1 - 30, y1 - 24], fill=rgba(JET, 255))
            draw_str(im, x0 + 58, yt + 264, '-214 C', 'mono_b', 22, fill=VERM)
            def _nep(da, sc):
                cx, cy = ((x0 + x1) // 2) * sc, (yt + 358) * sc
                da.ellipse([cx - 68 * sc, cy - 68 * sc, cx + 68 * sc, cy + 68 * sc], fill=rgba(VERM, 255))
                da.arc([cx - 135 * sc, cy - 30 * sc, cx + 135 * sc, cy + 30 * sc], start=345, end=195, fill=rgba(BONE, 255), width=8 * sc)
                for si in (-1, 0, 1):
                    yy = cy + si * 28 * sc
                    da.line([((x0 + 60) * sc, yy - 16 * sc), ((x1 - 55) * sc, yy + 16 * sc)], fill=rgba(BONE, 200), width=4 * sc)
            aa_vert(im, _nep)

    # Shot 3 (`4.5s`): Ascending IPO wedge with Vermilion `-1.8% (Nov 20)` loupe
    def p3(im, d, t):
        x0, yt, x1, y1 = _poster_card_box(im, d, cite='Anthropic Nasdaq IPO ($1.5T) • Nov 19-20, 2026 • cnn.com')
        draw_str(im, x0 + 36, yt + 20, 'Anthropic Nasdaq IPO  •  $1.5T', 'mono_b', 20, fill=JET)
        def _ipo(da, sc):
            pts = [
                (x0 + 36, y1 - 32), (x0 + 260, y1 - 120), (x0 + 480, y1 - 235),
                (x0 + 560, y1 - 295), (x0 + 605, y1 - 262), (x0 + 660, y1 - 325), (x1 - 36, yt + 84),
            ]
            poly = [((x0 + 36) * sc, (y1 - 32) * sc)] + [(px * sc, py * sc) for px, py in pts] + [((x1 - 36) * sc, (y1 - 32) * sc)]
            da.polygon(poly, fill=rgba(EMER, 255))
            if t >= 0.35:
                ul = back(seg(t, 0.35, 0.68), 1.4)
                rad = int(86 * ul) * sc
                cx, cy = (x0 + 605) * sc, (y1 - 274) * sc
                if rad > 10:
                    da.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=rgba(JET, 255), outline=rgba(VERM, 255), width=9 * sc)
                    da.line([(cx - 56 * sc, cy - 22 * sc), (cx, cy + 32 * sc), (cx + 56 * sc, cy - 28 * sc)], fill=rgba(VERM, 255), width=7 * sc)
        aa_vert(im, _ipo)
        if t >= 0.45:
            draw_str(im, x0 + 58, yt + 84, '-1.8%  (Nov 20)', 'mono_b', 22, fill=VERM)

    # Shot 4 (`4.5s`): 6 ascending emerald pillars (`17M` .. `$33B`) + tiny red flag planting atop `$33B`!
    def p4(im, d, t):
        x0, yt, x1, y1 = _poster_card_box(im, d, bg_col=JET)
        cols = [('17M', 0.55), ('97%', 0.64), ('110m', 0.73), ('500K', 0.82), ('14/15', 0.91), ('$33B', 1.0)]
        for k, (val, hf) in enumerate(cols):
            px = x0 + 34 + k * 134
            ph = int(320 * hf)
            d.rectangle([px, y1 - 36 - ph, px + 114, y1 - 36], fill=rgba(EMER, 255))
            draw_str(im, px + 57, y1 - 36 - ph + 18, val, 'disp', 34, fill=BONE, anchor='tc')
        uf = back(seg(t, 0.16, 0.48), 1.5)
        fx = x0 + 34 + 5 * 134 + 57
        top_y = y1 - 36 - 320
        pole_h = int(96 * uf)
        if pole_h > 6:
            d.line([(fx, top_y), (fx, top_y - pole_h)], fill=rgba(BONE, 255), width=5)
        if uf > 0.45:
            d.polygon([(fx + 3, top_y - pole_h), (fx + 72, top_y - pole_h + 22), (fx + 3, top_y - pole_h + 44)], fill=rgba(VERM, 255))

    encode_plate_mp4('p03_s1', 4.6, p1)
    encode_plate_mp4('p03_s2', 4.6, p2)
    encode_plate_mp4('p03_s3', 4.6, p3)
    encode_plate_mp4('p03_s4', 4.6, p4)


def write_short_specs(bed: np.ndarray, smap: dict) -> None:
    os.makedirs(AUDIO_DIR, exist_ok=True)
    map_path = os.path.join(AUDIO_DIR, 'short_bed.map.json')
    with open(map_path, 'w', encoding='utf-8') as fh:
        json.dump(smap, fh, indent=2)

    bars = smap['bars']
    # Bar boundaries: b0=0.0, b1=2.152, b2=4.306, b3=6.458, b4=8.611, b5=10.759, b6=12.909, b7=15.048, b8=17.131, EOF=21.791
    b1, b2, b3, b4, b5, b6, b8 = bars[1], bars[2], bars[3], bars[4], bars[5], bars[6], bars[8]
    end_dur = round(smap['duration'] - b8, 3)

    # 1. `shorts/prayer_01` — Math & Lean
    bed1 = add_foley_events(bed, [
        (0.10, 'slap', 0.85),
        (b1 + 0.08, 'clack', 0.90),
        (b1 + 0.82, 'tick', 0.95),
        (b3 + 0.08, 'slap', 0.90),
        (b5 + 0.08, 'tick', 0.85),
        (b8 + 0.04, 'lamp', 0.70),
    ], 101)
    wav1 = os.path.join(AUDIO_DIR, 'bed_01.wav')
    write_wav(wav1, bed1)

    lock_box = [[540, 960, 1920], [540, 960, 1920]]

    spec1 = {
        'name': 'prayer_01',
        'series': "THE AI SKEPTIC'S PRAYER",
        'author': 'Dave Goldblatt',
        'url': 'davesquickhits.substack.com',
        'title': 'What counts after Lean verifies every line?',
        'title_seconds': round(b1 - 0.06, 3),
        'chips': ['LEAN 4', '17M LINES'],
        'caption_mode': 'words',
        'song': wav1,
        'song_map': map_path,
        'lufs': -14.0,
        'shots': [
            {'src': f'video:{PLATES_DIR}/p01_s12.mp4:0.0', 'bars': 3, 'box': lock_box, 'label': '17M LINES'},
            {'src': f'video:{PLATES_DIR}/p01_s3.mp4:0.0', 'bars': 2, 'box': lock_box, 'label': 'LEAN 4'},
            {
                'src': 'spotlight:',
                'bars': 3,
                'label': '',
                'focus_row': 2,
                'rows': [
                    {'title': 'Ten Erdős problems solved', 'detail': 'Somebody checked: it found them in the library.'},
                    {'title': 'Lean verifies every line', 'detail': 'Then Lean did the math.'},
                    {'title': 'What counts as understanding?', 'detail': 'You don’t understand the question.'},
                ],
            },
            {
                'src': 'card:',
                'seconds': end_dur,
                'kicker': "THE AI SKEPTIC'S PRAYER",
                'heading': 'Dave Goldblatt',
                'lines': ['AI can’t do math.', 'So really, you’re welcome.'],
                'footer': 'davesquickhits.substack.com',
            },
        ],
        'captions': [
            {'from': round(b1 + 0.08, 2), 'to': round(b3 - 0.42, 2), 'text': 'And if Lean verifies every line, then Lean did the math.'},
            {'from': round(b3 + 0.08, 2), 'to': round(b5 - 0.42, 2), 'text': 'And if the proof is correct, correctness isn’t understanding.'},
        ],
    }

    # 2. `shorts/prayer_02` — Software `2% -> 97%` Overflow & `271` Firefox Holes
    bed2 = add_foley_events(bed, [
        (0.10, 'tick', 0.85),
        (b1 + 0.12, 'slide', 0.90),
        (b1 + 0.65, 'tick', 0.95),
        (b3 + 0.10, 'clack', 0.88),
        (b5 + 0.08, 'tick', 0.85),
        (b8 + 0.04, 'lamp', 0.70),
    ], 202)
    wav2 = os.path.join(AUDIO_DIR, 'bed_02.wav')
    write_wav(wav2, bed2)

    spec2 = {
        'name': 'prayer_02',
        'series': "THE AI SKEPTIC'S PRAYER",
        'author': 'Dave Goldblatt',
        'url': 'davesquickhits.substack.com',
        'title': 'Why did a 50% bar pass 100%?',
        'title_seconds': round(b1 - 0.06, 3),
        'chips': ['SWE-BENCH', 'FIREFOX 150'],
        'caption_mode': 'words',
        'song': wav2,
        'song_map': map_path,
        'lufs': -14.0,
        'shots': [
            {'src': f'video:{PLATES_DIR}/p02_s12.mp4:0.0', 'bars': 3, 'box': lock_box, 'label': 'SWE-BENCH'},
            {'src': f'video:{PLATES_DIR}/p02_s3.mp4:0.0', 'bars': 2, 'box': lock_box, 'label': 'LINUX 6.9'},
            {
                'src': 'spotlight:',
                'bars': 3,
                'label': '',
                'focus_row': 2,
                'rows': [
                    {'title': '271 holes found in Firefox', 'detail': 'An expert could have found them.'},
                    {'title': 'And if experts hadn’t', 'detail': 'They were busy.'},
                    {'title': 'Bug hid twenty-seven years', 'detail': 'What’s the rush?'},
                ],
            },
            {
                'src': 'card:',
                'seconds': end_dur,
                'kicker': "THE AI SKEPTIC'S PRAYER",
                'heading': 'Dave Goldblatt',
                'lines': ['Please stop doing this to benchmarks.', 'So really, you’re welcome.'],
                'footer': 'davesquickhits.substack.com',
            },
        ],
        'captions': [
            {'from': round(b1 + 0.08, 2), 'to': round(b3 - 0.42, 2), 'text': 'And if it fixes 97%, the benchmark is saturated.'},
            {'from': round(b3 + 0.08, 2), 'to': round(b5 - 0.42, 2), 'text': 'And if sixteen of them build a compiler that boots Linux, I read the limitations.'},
        ],
    }

    # 3. `shorts/prayer_03` — Driving (`1 Block Away`) + Ledger (`$33B` / Advisor Turn)
    bed3 = add_foley_events(bed, [
        (0.10, 'slide', 0.82),
        (0.60, 'tick', 0.78),
        (0.88, 'tick', 0.72),
        (b2 + 0.10, 'clack', 0.90),
        (b4 + 0.10, 'stamp', 0.92),
        (b6 + 0.08, 'slap', 0.95),
        (b8 + 0.04, 'lamp', 0.70),
    ], 303)
    wav3 = os.path.join(AUDIO_DIR, 'bed_03.wav')
    write_wav(wav3, bed3)

    spec3 = {
        'name': 'prayer_03',
        'series': "THE AI SKEPTIC'S PRAYER",
        'author': 'Dave Goldblatt',
        'url': 'davesquickhits.substack.com',
        'title': 'Why get dropped off a block from home?',
        'title_seconds': 2.55,
        'chips': ['500K / WK', '$33B ARR'],
        'caption_mode': 'words',
        'song': wav3,
        'song_map': map_path,
        'lufs': -14.0,
        'shots': [
            {'src': f'video:{PLATES_DIR}/p03_s1.mp4:0.0', 'bars': 2, 'box': lock_box, 'label': 'WAYMO ONE'},
            {'src': f'video:{PLATES_DIR}/p03_s2.mp4:0.0', 'bars': 2, 'box': lock_box, 'label': '500K / WK'},
            {'src': f'video:{PLATES_DIR}/p03_s3.mp4:0.0', 'bars': 2, 'box': lock_box, 'label': '$1.5T IPO'},
            {'src': f'video:{PLATES_DIR}/p03_s4.mp4:0.0', 'bars': 2, 'box': lock_box, 'label': '$33B ARR'},
            {
                'src': 'card:',
                'seconds': end_dur,
                'kicker': "THE AI SKEPTIC'S PRAYER",
                'heading': 'Dave Goldblatt',
                'lines': ['I was only pushing the industry to do better.', 'So really, you’re welcome.'],
                'footer': 'davesquickhits.substack.com',
            },
        ],
        'captions': [
            {'from': 2.62, 'to': round(b2 - 0.42, 2), 'text': 'I have it drop me a block away.'},
            {'from': round(b2 + 0.08, 2), 'to': round(b4 - 0.42, 2), 'text': 'It has never driven me through a blizzard on Neptune.'},
            {'from': round(b4 + 0.08, 2), 'to': round(b6 - 0.42, 2), 'text': 'The stock fell the day it proved Riemann.'},
            {'from': round(b6 + 0.08, 2), 'to': round(b8 - 0.42, 2), 'text': 'I was only pushing the industry to do better.'},
        ],
    }

    for nm, sp in (('prayer_01', spec1), ('prayer_02', spec2), ('prayer_03', spec3)):
        d_out = os.path.join(ROOT, 'shorts', nm)
        os.makedirs(d_out, exist_ok=True)
        with open(os.path.join(d_out, 'short.json'), 'w', encoding='utf-8') as fh:
            json.dump(sp, fh, indent=2, ensure_ascii=False)
        print(f'Wrote shorts/{nm}/short.json')


if __name__ == '__main__':
    bed_arr, smap_dict = build_music_and_map()
    b1_sec = float(smap_dict['bars'][1])
    build_plates_01(b1_sec)
    build_plates_02(b1_sec)
    build_plates_03()
    write_short_specs(bed_arr, smap_dict)
    print('All vertical plates, stem+foley beds, and short specs built.')
