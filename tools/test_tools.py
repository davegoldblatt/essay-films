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


class CraftAndShortsMechanicsTests(unittest.TestCase):
    def test_craft_audit_catches_plate_mirror_dash_and_robotic_sync(self) -> None:
        from essayfilm import craft
        from essayfilm.desk import Desk, P, from_pil

        class BadScene(Desk):
            name = "bad"
            rect = (-600, -400, 600, 400)  # too narrow for zoom 0.90 on 1920x1080!

            def build(self) -> None:
                im, _ = P.sheet(200, 200, 1.0, seed=1)
                sp = from_pil(im, 1.0)
                c1 = self.cap("c1", "This is not mere noise, but a test — with an em dash.", lead=1.0)
                # Robotic triple-sync at exact `c1`
                self.mv(sp, c1, 0.5, (200, 100, 0), (0, 0, 0), snd="paper")
                self.key(0.0, 0, 0, 0.90)
                self.key(c1, 80, 0, 1.00)

        errs, warns = craft.audit_scene(BadScene())
        self.assertTrue(any("outside plate.rect" in e for e in errs), errs)
        self.assertTrue(any("em/en dash" in w for w in warns), warns)
        self.assertTrue(any("not X, but Y" in w for w in warns), warns)
        self.assertTrue(any("same frame" in w for w in warns), warns)

    def test_shorts_audit_blocks_same_scene_jump_back_and_allows_clean_cut(self) -> None:
        from PIL import Image
        from essayfilm import shorts

        with tempfile.TemporaryDirectory() as tmp:
            img_p = os.path.join(tmp, "frame.png")
            Image.new("RGB", (1920, 1080), (40, 50, 60)).save(img_p)

            bad_spec = {
                "name": "bad_short",
                "title": "Why does the crop snap backward?",
                "shots": [
                    {"src": "image:frame.png", "seconds": 2.4, "box": [[960, 540, 1000], [960, 540, 920]]},
                    # Resets back to height 1000 (+8.7%, neither continuous nor >=15% cut!)
                    {"src": "image:frame.png", "seconds": 2.4, "box": [[960, 540, 1000], [960, 540, 940]]},
                    {"src": "card:", "seconds": 4.0, "lines": ["Line one.", "Line two."]},
                ],
            }
            rep_bad = shorts.audit_short(bad_spec, tmp)
            self.assertTrue(any("same-scene jump-back" in e for e in rep_bad["errors"]), rep_bad["errors"])

            good_spec = {
                "name": "good_short",
                "title": "Why does a decisive cut in feel intentional?",
                "shots": [
                    {"src": "image:frame.png", "seconds": 2.4, "box": [[960, 540, 1000], [960, 540, 920]]},
                    # >= 15% tighter zoom cut (720 / 920 = 0.78 <= 0.85)
                    {"src": "image:frame.png", "seconds": 2.4, "box": [[960, 540, 720], [960, 540, 690]]},
                    {"src": "card:", "seconds": 4.0, "lines": ["Line one.", "Line two."]},
                ],
            }
            rep_good = shorts.audit_short(good_spec, tmp)
            self.assertEqual(rep_good["errors"], [])

    def test_essay_images_ingest_props_uv_and_short_card_fit(self) -> None:
        from PIL import Image, ImageDraw
        from essayfilm import craft, props, shorts
        from tools import ingest_essay

        with tempfile.TemporaryDirectory() as tmp:
            # Create a synthetic 16:9 chart PNG (white ground, black axes) and an HTML post referencing it via Substack CDN
            chart_src = os.path.join(tmp, "raw_chart.png")
            im = Image.new("RGB", (800, 450), (252, 252, 250))
            d = ImageDraw.Draw(im)
            d.line([(60, 390), (740, 390)], fill=(20, 20, 20), width=4)
            d.line([(60, 60), (60, 390)], fill=(20, 20, 20), width=4)
            d.line([(60, 350), (400, 240), (720, 90)], fill=(200, 40, 30), width=6)
            im.save(chart_src)

            html_p = os.path.join(tmp, "post.html")
            with open(html_p, "w") as f:
                f.write(f'<figure><img src="{chart_src}" alt="Figure 1: growth rate"><figcaption>Quarterly rate</figcaption></figure>')

            assets_dir = os.path.join(tmp, "film_dir", "assets")
            manifest = ingest_essay.ingest(html_p, assets_dir)
            self.assertEqual(len(manifest), 1)
            self.assertEqual(manifest[0]["role"], "graph")
            self.assertEqual(manifest[0]["caption"], "Quarterly rate")

            # Check Substack CDN URL unwrapping
            wrapped = "https://substackcdn.com/image/fetch/w_1456,c_limit,f_auto/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fabc.png"
            self.assertEqual(ingest_essay.unwrap_substack_url(wrapped), "https://substack-post-media.s3.amazonaws.com/public/images/abc.png")

            # Unused asset audit warns until referenced
            warns = craft.audit_essay_assets(os.path.join(tmp, "film_dir"))
            self.assertEqual(len(warns), 1)
            with open(os.path.join(tmp, "film_dir", "PRODUCTION_LOG.md"), "w") as f:
                f.write("Staged fig_01.png in S02.")
            self.assertEqual(craft.audit_essay_assets(os.path.join(tmp, "film_dir")), [])

            # Desk figure_sheet & meme_card mount cleanly and expose normalized uv(u, v) mapper
            fig_path = os.path.join(assets_dir, "fig_01.png")
            fig = props.figure_sheet(fig_path, caption="Quarterly rate", tag="FIG. 1", w=800, s=1.2)
            x0, y0 = fig.uv(0.0, 0.0)
            x1, y1 = fig.uv(1.0, 1.0)
            self.assertAlmostEqual(x1 - x0, fig.img_size[0], places=2)
            self.assertAlmostEqual(y1 - y0, fig.img_size[1], places=2)
            meme = props.meme_card(fig_path, caption="@handle", w=600, s=1.2)
            self.assertGreater(meme.w, 590)

            # 9:16 short warns on uncropped landscape graph without fit="card", and renders cleanly with fit="card"
            warn_spec = {
                "name": "w",
                "title": "Why did the curve spike?",
                "shots": [{"src": "image:assets/fig_01.png", "seconds": 2.5}, {"src": "card:", "seconds": 4.0}],
            }
            rep_w = shorts.audit_short(warn_spec, os.path.join(tmp, "film_dir"))
            self.assertTrue(any("blind 9:16 center-crop" in w for w in rep_w["warnings"]))

            fit_frame = shorts.render_shot_window(np.asarray(im), {"dur": 2.5, "fit": "card"}, 1.0, 30)
            self.assertEqual(fit_frame.shape, (1920, 1080, 3))

    def test_ten_variant_tournament_audit_surfaces_and_review_html(self) -> None:
        import json
        from PIL import Image
        from essayfilm import craft, desk, project, shorts, variants
        from tools import build_review_page

        # 1. Template 10-variant ladder passes with 0 errors and 0 warnings
        tpl = project.load("_template")
        rep = variants.audit_variants(tpl)
        self.assertEqual(len(rep["classes"]), 10)
        self.assertEqual(rep["errors"], [])
        self.assertEqual(rep["warnings"], [])

        # 2. Alternate world surfaces build valid plates cleanly
        for surf in ("paper", "slate", "blueprint", "ledger"):
            pl = desk.surface_plate(surf, -400, -300, 400, 300, 0.5)
            self.assertEqual(pl.img.shape, (300, 400, 3))

        # 3. Review HTML includes variance badge, stealable hint, Base button, and favorite-part input
        with tempfile.TemporaryDirectory() as tmp:
            html_out = os.path.join(tmp, "REVIEW-variants.html")
            html_str = build_review_page.build_html(
                [{
                    "group": "High variance",
                    "label": "V07 - AUDIT LEDGER",
                    "path": os.path.join(tmp, "v07.mp4"),
                    "variance": 7,
                    "note": "Ruled accounting ledger",
                    "stealable": "Ticking unread-proofs HUD counter",
                    "wide": True,
                }],
                "Variant Tournament",
                html_out,
            )
            self.assertIn("VAR ", html_str)
            self.assertIn("Ticking unread-proofs HUD counter", html_str)
            self.assertIn('data-vote="base"', html_str)
            self.assertIn("Favorite part to steal", html_str)

            # 4. Production log synthesis check flags uncompleted tournament pick
            with open(os.path.join(tmp, "variants.py"), "w") as f:
                f.write("def variants(): return []\n")
            with open(os.path.join(tmp, "PRODUCTION_LOG.md"), "w") as f:
                f.write(
                    "# Log\n## Topic reading\n- X\n## Ten escalating-variance cuts\n- V01\n"
                    "## Synthesis: favorite parts\n- Winning base: (stop after ./film x variants and let Dave pick)\n"
                    "## Prop text\n- None\n"
                )
            log_notes = craft.audit_production_log(tmp)
            self.assertTrue(any("awaiting Dave's variant pick" in n for n in log_notes), log_notes)

            # 5. 9:16 multi-variant short tournament enforces monotonic variance = 1..N
            img_p = os.path.join(tmp, "f.png")
            Image.new("RGB", (1080, 1920), (30, 35, 45)).save(img_p)
            bad_vjson = os.path.join(tmp, "bad_variants.json")
            good_vjson = os.path.join(tmp, "good_variants.json")
            base_def = {
                "title": "Why test ten escalating versions first?",
                "shots": [
                    {"src": "image:f.png", "seconds": 2.4},
                    {"src": "card:", "seconds": 4.0, "lines": ["Pick the winner.", "Steal the best parts."]},
                ],
            }
            with open(bad_vjson, "w") as f:
                json.dump({"defaults": base_def, "variants": [{"name": "v01", "variance": 2}, {"name": "v02", "variance": 1}]}, f)
            self.assertEqual(shorts.render_short(bad_vjson, audit_only=True), 1)

            with open(good_vjson, "w") as f:
                json.dump({
                    "defaults": base_def,
                    "variants": [
                        {"name": f"v{i:02d}", "variance": i, "pitch": f"Pitch {i}", "stealable": f"Part {i}"}
                        for i in range(1, 11)
                    ],
                }, f)
            self.assertEqual(shorts.render_short(good_vjson, audit_only=True), 0)


if __name__ == "__main__":
    unittest.main()
