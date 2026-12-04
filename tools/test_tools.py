#!/usr/bin/env python3
"""Unit tests for shared math and QA boundary helpers in `tools/`."""
from __future__ import annotations

import os
import tempfile
import unittest
import numpy as np

from tools import check_video, music_bed, song_map


class SongMapTests(unittest.TestCase):
    def test_tracks_accelerating_drum_click_track(self) -> None:
        sr = 22050
        # Build a synthetic kick+snare click track that speeds up smoothly from 100 BPM to 112 BPM over 16 seconds
        beats_true = [0.40]
        p = 60.0 / 100.0
        while beats_true[-1] + p < 15.5:
            beats_true.append(beats_true[-1] + p)
            p *= 0.995
        y = np.zeros(int(16.0 * sr), dtype=np.float32)
        t_hit = np.arange(int(0.035 * sr)) / sr
        kick = (np.sin(2 * np.pi * 85.0 * t_hit) * np.exp(-t_hit / 0.010)).astype(np.float32)
        hi = (np.sin(2 * np.pi * 900.0 * t_hit) * np.exp(-t_hit / 0.006) * 0.4).astype(np.float32)
        for idx, b in enumerate(beats_true):
            i0 = int(b * sr)
            burst = (kick + hi) if (idx % 4 == 0) else (hi + 0.25 * kick)
            y[i0 : i0 + len(burst)] += burst

        oenv, t = song_map.onset_envelope(y, sr=sr)
        tempo = song_map.choose_tempo(oenv, t, 102.0)
        self.assertTrue(95.0 <= tempo <= 115.0, f"unexpected tempo {tempo}")
        mapped = song_map.track_beats(oenv, t, tempo)
        errors = [min(abs(b - m) for m in mapped) for b in beats_true[2:-1]]
        self.assertLess(float(np.median(errors)), 0.035)

        bars = song_map.find_downbeats(y, sr, mapped, beats_per_bar=4)
        true_bars = beats_true[::4]
        bar_errors = [min(abs(tb - mb) for mb in bars) for tb in true_bars[1:]]
        self.assertLess(float(np.median(bar_errors)), 0.045)


class MusicBedTests(unittest.TestCase):
    def test_stem_bed_gates_vocals_and_splices_ending(self) -> None:
        sr = music_bed.SR
        dur = 6.0
        t = np.arange(int(dur * sr)) / sr
        band = np.column_stack([0.2 * np.sin(2 * np.pi * 220 * t)] * 2)
        # Vocals silent at 1.0s and 2.0s, active between 1.2s and 1.8s, plus active at 0.3s (outside window)
        vox = np.zeros_like(band)
        vox[int(0.2 * sr) : int(0.6 * sr)] = 0.3 * np.sin(2 * np.pi * 440 * t[: int(0.4 * sr)])[:, None]
        vox[int(1.2 * sr) : int(1.8 * sr)] = 0.3 * np.sin(2 * np.pi * 440 * t[: int(0.6 * sr)])[:, None]
        full = (band + vox) * 1.25

        with tempfile.TemporaryDirectory() as tmp:
            p_band = os.path.join(tmp, "0 Drums.wav")
            p_vox = os.path.join(tmp, "1 Lead Vocals.wav")
            music_bed.write_wav16(p_band, band, sr=sr)
            music_bed.write_wav16(p_vox, vox, sr=sr)

            beats = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5]
            bed, warnings = music_bed.build_stem_bed(
                [p_band, p_vox],
                windows=[(1.0, 2.0, 0.03)],
                full_audio=full,
                end_join=(2.0, 5.0),
                beats=beats,
                sr=sr,
            )
            self.assertEqual(warnings, [])
            # Total duration should be 2.0s + (6.0 - 5.0)s = 3.0s
            self.assertAlmostEqual(len(bed) / sr, 3.0, places=2)
            # At 0.4s, vocals were muted so bed matches scaled band only (~0.25 peak, not 0.625)
            seg_muted = np.abs(bed[int(0.35 * sr) : int(0.45 * sr), 0]).max()
            seg_open = np.abs(bed[int(1.45 * sr) : int(1.55 * sr), 0]).max()
            self.assertLess(seg_muted, 0.30)
            self.assertGreater(seg_open, 0.45)

    def test_warns_when_vocal_window_cuts_active_singing(self) -> None:
        sr = music_bed.SR
        t = np.arange(int(3.0 * sr)) / sr
        band = np.column_stack([0.1 * np.sin(2 * np.pi * 200 * t)] * 2)
        vox = np.column_stack([0.35 * np.sin(2 * np.pi * 440 * t)] * 2)  # continuous singing, no silence gap
        with tempfile.TemporaryDirectory() as tmp:
            p_band = os.path.join(tmp, "0 Bass.wav")
            p_vox = os.path.join(tmp, "1 Vocals.wav")
            music_bed.write_wav16(p_band, band, sr=sr)
            music_bed.write_wav16(p_vox, vox, sr=sr)
            _, warnings = music_bed.build_stem_bed([p_band, p_vox], windows=[(0.5, 1.5, 0.03)], sr=sr)
            self.assertEqual(len(warnings), 2)


class CheckVideoTests(unittest.TestCase):
    def test_detects_same_scene_jump_back_but_allows_clean_cut(self) -> None:
        # 24 frames of 240x135 grayscale: smooth slow pan of a gradient pattern, with a sudden snap-back at frame 10
        yy, xx = np.mgrid[0:240, 0:135].astype(np.float32)
        frames = []
        for i in range(20):
            shift = i * 0.2 if i < 10 else (i - 10) * 0.2  # snaps back by 2.0 px at frame 10!
            fr = np.clip(120.0 + 60.0 * np.sin((xx + shift) / 7.0) + 40.0 * np.cos(yy / 11.0), 0, 255)
            frames.append(fr)
        # At frame 16, cut to a totally unrelated scene
        for _ in range(16, 24):
            frames.append(np.clip(80.0 + 90.0 * ((xx * yy) % 13) / 13.0, 0, 255))
        arr = np.stack(frames[:24], axis=0)

        res = check_video.detect_cut_jumps(arr, [(10, "same_scene"), (16, "new_scene")], band=slice(40, 115))
        by_f = {r["frame"]: r for r in res}
        self.assertTrue(by_f[10]["jump"])
        self.assertFalse(by_f[16]["jump"])

    def test_distinguishes_30_on_24_stutter_from_smooth_slow_motion(self) -> None:
        yy, xx = np.mgrid[0:135, 0:240].astype(np.float32)
        # Smooth slow motion: steady ~0.35 delta every frame -> should NOT flag stutter
        smooth = np.stack([100.0 + 50.0 * np.sin((xx + i * 0.12) / 6.0) for i in range(30)], axis=0)
        r_smooth = check_video.analyze_motion(smooth, 30.0)
        self.assertFalse(r_smooth["stutter"])

        # 24 fps clip duplicated every 5th frame into 30 fps -> SHOULD flag stutter
        src24 = [100.0 + 50.0 * np.sin((xx + i * 0.6) / 6.0) for i in range(24)]
        pulldown30 = [src24[int(i * 24 / 30)] for i in range(30)]
        r_stutter = check_video.analyze_motion(np.stack(pulldown30, axis=0), 30.0)
        self.assertTrue(r_stutter["stutter"])

    def test_speech_boundary_flags_clipped_word_and_passes_silence(self) -> None:
        sr = 16000
        a = np.zeros(3 * sr, dtype=np.float32)
        t = np.arange(int(1.2 * sr)) / sr
        # Voice speaks from 0.2s to 1.4s, then silence from 1.4s onward
        a[int(0.2 * sr) : int(1.4 * sr)] = 0.25 * np.sin(2 * np.pi * 190 * t)
        res = check_video.check_speech_boundaries(a, [1.36, 1.60], sr=sr)
        self.assertTrue(res[0]["ends_in_speech"])   # cut at 1.36s clips speech!
        self.assertFalse(res[1]["ends_in_speech"])  # cut at 1.60s has >150ms silence


if __name__ == "__main__":
    unittest.main()
