"""Tempo-, chord-, and loudness-matched additive stem score for `films/prayer` ("The AI Skeptic's Prayer").

Eliminates all mid-phrase cuts and loudness/tempo jumps in `Curious_Forward_Motion` (`99.85s`, B Major):
  1. Never jumps backward across the song's `113 BPM -> 120 BPM` acceleration (`bar 22 -> bar 23`):
     - Stage 1 (`113 BPM` steady): repeats the identical 10-bar harmonic phrase `bar 11..21` (`23.58s..44.79s`,
       `0.08 dB` match, `0.78` chroma match) during `S01..S03` (before Percussion/Drums enter).
     - Stage 2 (`120.0 BPM` steady): repeats the identical 8-bar climax phrase `bar 26..34` (`54.93s..70.93s`,
       `0.79 dB` match, `0.815` chroma match, `2.000s/bar`).
     - Final `45 seconds` (`3:52.4 .. 4:37.3`, covering `S06`'s quotes/pillars/flag plant AND all of `S07`):
       plays `54.93s .. 99.85s` as **100% unedited original master audio** resolving naturally on the final chord.
  2. Split stem crossfades:
     - Sustained harmonic stems (`Keyboard`, `Synth`, `Bass`, `Guitar`) use a `1-bar` (`~2.0s`) equal-power
       crossfade so sustained chords melt invisibly with zero clicks.
     - Transient percussive stems (`Percussion`, `Drums`) use a `22 ms` pre-downbeat crossfade (`26..4 ms`
       before the beat-1 kick transient) on the exact same sample grid so kicks/snares never double-hit or flam.
"""
from __future__ import annotations

import json
import os
import numpy as np
from essayfilm.mix import SR, env, gain as g, stems
from essayfilm.project import ROOT

AEON_MUSIC = os.path.join(ROOT, 'films', 'aeon', 'music')
CFM_DIR = os.path.join(AEON_MUSIC, 'Curious_Forward_Motion')
CFM_MAP = os.path.join(ROOT, 'work', 'shorts_audio', 'cfm.map.json')
STEM_LS = 0.8494


def _build_seamless_plan(total_s: float, bars: list[float], end_s: float = 99.85) -> tuple[float, list[tuple[float, float]]]:
    """Build `(start_offset_s, [(s0, s1), ...])` using only tempo- & chord-matched repeats (`21->11` and `34->26`),
    leaving the final ~45 seconds (`54.93s .. 99.85s`) completely unedited through EOF.
    """
    b11, b21 = float(bars[11]), float(bars[21])   # 23.577s .. 44.786s (21.209s @ steady 113 BPM, 0.08 dB diff)
    b26, b34 = float(bars[26]), float(bars[34])   # 54.934s .. 70.932s (15.998s @ steady 120 BPM, 0.79 dB diff)
    sp1 = b21 - b11
    sp2 = b34 - b26

    # Pick `(M, N)` so `99.85 + M*sp1 + N*sp2` lands `0.8 .. 4.2s` below `total_s` (giving a ~1..3s opening breath)
    target_end = total_s - 0.18
    best = (6, 3)
    best_err = 1e9
    for M in range(1, 9):
        for N in range(1, 6):
            st = target_end - (end_s + M * sp1 + N * sp2)
            if 0.6 <= st <= 4.6 and abs(st - 2.1) < best_err:
                best_err = abs(st - 2.1)
                best = (M, N)
    M, N = best
    start_t = max(0.4, target_end - (end_s + M * sp1 + N * sp2))

    segs: list[tuple[float, float]] = [(0.0, b21)]
    for _ in range(M - 1):
        segs.append((b11, b21))
    segs.append((b11, b34))
    for _ in range(N - 1):
        segs.append((b26, b34))
    segs.append((b26, end_s))
    return start_t, segs


def _render_stem(src: np.ndarray, total_samples: int, start_t: float, segs: list[tuple[float, float]], percussive: bool) -> np.ndarray:
    """Render `segs` onto `total_samples` starting at `start_t` with zero cumulative drift:
      - `percussive=False`: 1-bar (`1.95s`) pre-downbeat equal-power harmonic crossfade (`[s1 - xf .. s1]` <-> `[next_s0 - xf .. next_s0]`).
      - `percussive=True`: 22 ms pre-transient splice (`[s1 - 26ms .. s1 - 4ms]`) so beat-1 kick attacks never flam.
    """
    out = np.zeros((total_samples, 2), dtype=np.float32)
    pos = int(round(start_t * SR))

    if percussive:
        lead = int(round(0.026 * SR))
        xf = int(round(0.022 * SR))
    else:
        lead = int(round(1.950 * SR))
        xf = lead

    w_in = np.sin(np.linspace(0.0, np.pi / 2.0, xf, dtype=np.float32))[:, None]
    w_out = np.cos(np.linspace(0.0, np.pi / 2.0, xf, dtype=np.float32))[:, None]

    for idx, (s0, s1) in enumerate(segs):
        if pos >= total_samples:
            break
        i0 = int(round(s0 * SR))
        i1 = min(len(src), int(round(s1 * SR)))
        take = min(i1 - i0, total_samples - pos)
        if take <= 0:
            continue

        chunk = src[i0 : i0 + take].copy()

        # Smooth pre-downbeat crossfade ending `lead - xf` samples before the exact bar downbeat `pos`
        if idx > 0 and pos >= lead and i0 >= lead:
            p_xf0 = pos - lead
            s_xf0 = i0 - lead
            out[p_xf0 : p_xf0 + xf] = out[p_xf0 : p_xf0 + xf] * w_out + src[s_xf0 : s_xf0 + xf] * w_in
            if lead > xf:
                # For percussive stems, `[pos - 4ms .. pos]` already comes cleanly from the incoming bar's pre-attack
                tail_gap = lead - xf
                out[p_xf0 + xf : pos] = src[s_xf0 + xf : i0]

        if idx == len(segs) - 1:
            taper = min(take, int(round(0.18 * SR)))
            if taper > 0:
                chunk[-taper:] *= np.linspace(1.0, 0.0, taper, dtype=np.float32)[:, None]

        out[pos : pos + take] = chunk
        pos += take

    return out


def music(tl):
    n, total, off = tl.n, tl.total, tl.off
    bars = json.load(open(CFM_MAP, encoding='utf-8'))['bars']
    start_t, segs = _build_seamless_plan(total, bars, end_s=99.85)

    entries = [
        ('Keyboard',   False, max(0.8, start_t), 2.0),
        ('Synth',      False, off['s02'],        1.8),
        ('Bass',       False, off['s03'],        1.6),
        ('Guitar',     False, off['s04'],        1.6),
        ('Percussion', True,  off['s05'],        1.5),
        ('Drums',      True,  off['s06'],        1.5),
    ]

    t_end = n / float(SR)
    t_s07 = off['s07']
    tt = np.arange(n, dtype=np.float32) / SR
    bus = np.zeros((n, 2), dtype=np.float32)

    for nm, is_perc, t_in, fade_s in entries:
        raw = stems(CFM_DIR, (nm,)) * STEM_LS
        tr = _render_stem(raw, n, start_t, segs, percussive=is_perc)
        tr *= env(n, [(t_in, t_end)], fade=fade_s)
        if is_perc:
            # Gentle 3.5 dB ease entering S07, aligning with the song's own natural bar-39 outro breakdown
            duck = 1.0 - (1.0 - g(-3.5)) * np.clip((tt - (t_s07 - 0.8)) / 2.4, 0.0, 1.0)
            tr *= duck[:, None]
        bus += tr

    prog = np.clip((tt - off['s01']) / max(1.0, off['s06'] - off['s01']), 0.0, 1.0)
    gain_curve = (g(-13.2) + (g(-9.0) - g(-13.2)) * prog)[:, None]
    return bus * gain_curve
