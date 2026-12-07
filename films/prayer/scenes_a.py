"""Scenes S01, S02, S03 for `films/prayer` ("The AI Skeptic's Prayer", v3 Diptych).

  - Standalone naked title slides (`"AI can’t do math."`, `"AI can’t write software."`, `"AI can’t make video."`).
  - Left pane (`0..856`): pure cumulative essay verse, zero labels or commentary.
  - Right pane (`856..1920`): pure silent visualizations + real 30-fps animated Will Smith GIFs (`will_smith_2023.gif`,
    `will_smith_2025.gif`) + unmarked bibliographic citations at bottom-right.
"""
import math
from poster import *


# ==============================================================================
# S01: Mathematics — Ratcheting Red Finish Line vs. Mounting Formal Proofs
# ==============================================================================

class S01(DiptychScene):
    name = 's01'
    opening_title = ('The AI Skeptic’s Prayer', 'by Dave Goldblatt')

    def build(s):
        s.hold('film_title', 3.55)
        c1 = s.cap('c1', 'AI can’t do math.', dur=3.45)
        s.hold('ch1_gap', 0.25)
        c2 = s.cap('c2', 'And if it gets an answer, show the work.', lead=0.18)
        c3 = s.cap('c3', 'And if it shows the work, somebody check it.', lead=0.20)
        c4 = s.cap('c4', 'And if it says it solved ten Erdős problems, somebody checked: it found them in the library.', lead=0.22)
        c5 = s.cap('c5', 'And if it proves Riemann, I’ll believe it when a machine verifies every line.', lead=0.22)
        s.breath('b1', 1.45)
        c6 = s.cap('c6', 'And if Lean verifies every line, then Lean did the math.', lead=0.20)
        c7 = s.cap('c7', 'And if independent checkers agree, that’s several machines making the same excuse.', lead=0.22)
        c8 = s.cap('c8', 'And if the proof is correct, correctness isn’t understanding.', lead=0.20)
        c9 = s.cap('c9', 'And if you ask what would count as understanding, you don’t understand the question.', lead=0.26)
        s.hold('end', 1.10)

        s.ts = [c1, c2, c3, c4, c5, c6, c7, c8, c9]

        s.act('film_open', 0.12, 0.22, (960, 520), 'tick', vol=0.72)
        s.act('open', c1 + 0.08, 0.22, (960, 540), 'stamp', vol=0.92)
        s.act('ans', c2 + 0.06, 0.20, (1100, 480), 'clack', vol=0.84)
        s.act('r1', c2 + 0.36, 0.20, (1240, 480), 'tick', vol=0.92)
        s.act('work', c3 - 0.08, 0.20, (1240, 480), 'slide', dur=0.35, vol=0.78)
        s.act('r2', c3 + 0.26, 0.20, (1390, 480), 'tick', vol=0.92)

        s.act('erdos', c4 - 0.10, 0.22, (1320, 460), 'tick', vol=0.84)
        for k in range(1, 10):
            s.snd(c4 - 0.10 + k * 0.085, 'tick', vol=0.78 if k < 3 else 0.25)
        s.act('r3', c4 + 0.86, 0.20, (1520, 480), 'slap', vol=0.86)

        s.act('riem', c5 - 0.10, 0.22, (1340, 480), 'stamp', vol=0.92)
        s.act('r4', c5 + 0.28, 0.20, (1630, 480), 'tick', vol=0.92)
        s.act('lean', c6 - 0.10, 0.22, (1360, 480), 'clack', vol=0.88)
        s.act('r5', c6 + 0.26, 0.20, (1720, 480), 'tick', vol=0.92)
        s.act('chk3', c7 - 0.10, 0.22, (1360, 480), 'tick', vol=0.84)
        s.snd(c7 + 0.06, 'tick', vol=0.74)
        s.snd(c7 + 0.22, 'tick', vol=0.74)
        s.act('r6', c7 + 0.48, 0.20, (1800, 480), 'tick', vol=0.92)
        s.act('neq', c8 - 0.08, 0.22, (1388, 480), 'slap', vol=0.88)
        s.act('r7', c8 + 0.26, 0.20, (1855, 480), 'tick', vol=0.92)
        s.act('off', c9 - 0.06, 0.26, (1388, 500), 'clack', vol=1.10)

    def _bar_x(s, t):
        stops = [
            (0.0, 1140.0),
            (s.ts[1] + 0.34, 1275.0),
            (s.ts[2] + 0.24, 1415.0),
            (s.ts[3] + 0.84, 1540.0),
            (s.ts[4] + 0.26, 1645.0),
            (s.ts[5] + 0.24, 1735.0),
            (s.ts[6] + 0.46, 1810.0),
            (s.ts[7] + 0.24, 1865.0),
            (s.ts[8] - 0.06, 2060.0),
        ]
        cur = stops[0][1]
        for ts, nx in stops[1:]:
            if t >= ts:
                u = back(seg(t, ts, ts + 0.26), 1.3)
                cur = lerp(cur, nx, u)
        return cur

    def paint_visual(s, im, d, t, beat_idx):
        ts = s.ts
        bx = int(round(s._bar_x(t)))

        # Ghost trail of every abandoned threshold notch
        for gx in (1140, 1275, 1415, 1540, 1645, 1735, 1810, 1865):
            if bx > gx + 28:
                for yy in range(136, 896, 22):
                    d.line([(gx, yy), (gx, min(896, yy + 10))], fill=rgba(RULE_LIGHT, 230), width=2)

        if beat_idx == 1:
            # Boxed numeric answer `42` -> empty lined proof sheet appears past the moved line
            u = eo(seg(t, ts[1] - 0.08, ts[1] + 0.22), 3)
            d.rectangle([RX0, 340, RX0 + int(210 * u), 620], fill=rgba(EMER, 255))
            if u > 0.60:
                draw_str(im, RX0 + 105, 412, '42', 'disp', 112, fill=BONE, anchor='tc')
            if t >= ts[1] + 0.36:
                al = int(255 * seg(t, ts[1] + 0.36, ts[1] + 0.56))
                d.rectangle([bx + 36, 250, RX1 - 24, 710], fill=rgba(BONE, al), outline=rgba(RULE_LIGHT, al), width=3)
                for r_i in range(7):
                    yy = 310 + r_i * 54
                    draw_str(im, bx + 62, yy - 12, f'{r_i + 1}.', 'mono', 18, fill=STONE, alpha=al)
                    d.line([(bx + 100, yy + 12), (RX1 - 56, yy + 12)], fill=rgba(RULE_LIGHT, al), width=2)
            draw_cite(im, d, 'Cobbe et al., GSM8K  •  OpenAI / arXiv, Oct 2021  •  arxiv.org/abs/2110.14168')

        elif beat_idx == 2:
            # Populated 14-line derivation sheet -> red `[ ? ]` verification box beyond moved line
            d.rectangle([RX0, 230, 1380, 730], fill=rgba(JET, 255))
            u = eo(seg(t, ts[2] - 0.10, ts[2] + 0.28), 3)
            n_rows = int(round(9 * u))
            for r_i in range(n_rows):
                yy = 272 + r_i * 48
                draw_str(im, RX0 + 28, yy, f'{r_i + 1:02d}', 'mono_b', 17, fill=EMER)
                rw = 340 if r_i % 2 == 0 else 260
                d.rectangle([RX0 + 76, yy + 6, RX0 + 76 + rw, yy + 20], fill=rgba(BONE, 230))
            if t >= ts[2] + 0.26:
                al = int(255 * seg(t, ts[2] + 0.26, ts[2] + 0.46))
                d.rectangle([bx + 34, 390, bx + 190, 570], outline=rgba(VERM, al), width=5)
                draw_str(im, bx + 112, 424, '?', 'disp', 96, fill=VERM, alpha=al, anchor='tc')
            draw_cite(im, d, 'Wei et al., Chain-of-Thought Prompting  •  Google Brain / NeurIPS, Jan 2022  •  arxiv.org/abs/2201.11903')

        elif beat_idx == 3:
            # 5x2 grid of 10 Erdős tiles -> library archive call-number slips stamp onto each tile
            yrs = ('1974', '1981', '1968', '1989', '1992', '1977', '1985', '1996', '1971', '1983')
            for k in range(10):
                col_i, row_i = k % 5, k // 5
                gx0 = RX0 + col_i * 116
                gy0 = 275 + row_i * 214
                d.rectangle([gx0, gy0, gx0 + 104, gy0 + 192], outline=rgba(RULE_LIGHT, 255), width=2)
                tk = ts[3] - 0.10 + k * 0.085
                if t >= tk:
                    uk = eo(seg(t, tk, tk + 0.18), 3)
                    d.rectangle([gx0, gy0, gx0 + int(104 * uk), gy0 + int(192 * uk)], fill=rgba(EMER, 255))
                    if uk > 0.72:
                        draw_str(im, gx0 + 52, gy0 + 44, f'#{k + 1}', 'disp', 46, fill=BONE, anchor='tc')
                if t >= ts[3] + 0.86:
                    al_s = int(255 * seg(t, ts[3] + 0.86, ts[3] + 1.10))
                    d.rectangle([gx0 + 6, gy0 + 126, gx0 + 98, gy0 + 182], fill=rgba(VERM, al_s))
                    draw_str(im, gx0 + 52, gy0 + 134, 'QA.241', 'mono_b', 13, fill=BONE, alpha=al_s, anchor='tc')
                    draw_str(im, gx0 + 52, gy0 + 154, yrs[k], 'mono_b', 15, fill=BONE, alpha=al_s, anchor='tc')
            draw_cite(im, d, 'Sebastien Bubeck & Thomas Bloom  •  erdosproblems.com / TechCrunch, Oct 2025')

        elif beat_idx == 4:
            # Riemann monolith (`Re(s) = 1/2`, `17,000,000`)
            u = eo(seg(t, ts[4] - 0.10, ts[4] + 0.24), 3)
            mw = int(680 * u)
            d.rectangle([RX0, 225, RX0 + mw, 735], fill=rgba(JET, 255))
            if mw > 380:
                draw_str(im, RX0 + 44, 272, 'Re(s) = 1/2', 'mono_b', 30, fill=EMER)
                draw_str(im, RX0 + 44, 344, '17,000,000', 'disp', 118, fill=BONE)
                draw_str(im, RX0 + 44, 504, 'LINES', 'mono_b', 26, fill=STONE_DARK)
                for r_i in range(5):
                    d.rectangle([RX0 + 44, 570 + r_i * 24, RX0 + 610, 580 + r_i * 24], fill=rgba(EMER, 190))
            draw_cite(im, d, 'Levent Alpoge & Claude, Formal Riemann Proof  •  Anthropic, Nov 20, 2026  •  anthropic.com')

        elif beat_idx == 5:
            # Lean 4 green sweep across the 17M-line monolith + authorship badge flip (`Claude` -> `Lean 4`)
            d.rectangle([RX0, 225, RX0 + 750, 735], fill=rgba(JET, 255))
            u = eo(seg(t, ts[5] - 0.10, ts[5] + 0.30), 3)
            d.rectangle([RX0, 225, RX0 + int(750 * u), 735], fill=rgba(EMER, 255))
            if u > 0.45:
                draw_str(im, RX0 + 44, 286, 'Lean 4', 'disp', 116, fill=BONE)
                draw_str(im, RX0 + 44, 444, '0 sorries', 'mono_b', 32, fill=BONE)
                aa_shapes(im, lambda da, sc: draw_check(da, (RX0 + 640) * sc, 370 * sc, r=46 * sc, stroke=14 * sc, fill=BONE))
            if t >= ts[5] + 0.28:
                al = int(255 * seg(t, ts[5] + 0.28, ts[5] + 0.50))
                d.rectangle([RX0 + 44, 560, RX0 + 310, 636], fill=rgba(JET, al))
                w_cl = draw_str(im, RX0 + 70, 582, 'Claude', 'mono_b', 26, fill=STONE_DARK, alpha=al)
                d.line([(RX0 + 66, 598), (RX0 + 74 + int(w_cl), 598)], fill=rgba(VERM, al), width=4)
                draw_arrow_h(d, RX0 + 205, RX0 + 275, 598, stroke=5, head=13, fill=BONE, alpha=al)
                d.rectangle([RX0 + 324, 560, RX0 + 540, 636], fill=rgba(VERM, al))
                draw_str(im, RX0 + 432, 582, 'Lean 4', 'mono_b', 26, fill=BONE, alpha=al, anchor='tc')
            draw_cite(im, d, 'Lean FRO & Mathlib Initiative Certification  •  Nov 2026  •  lean-lang.org')

        elif beat_idx == 6:
            # Three independent proof kernels lock green (`Lean 4`, `HOL Light`, `Isabelle`)
            kernels = (
                (ts[6] - 0.10, 'Lean 4'),
                (ts[6] + 0.06, 'HOL Light'),
                (ts[6] + 0.22, 'Isabelle / Metamath'),
            )
            for idx, (tc_k, nm_k) in enumerate(kernels):
                if t < tc_k:
                    continue
                uk = eo(seg(t, tc_k, tc_k + 0.22), 3)
                yy = 230 + idx * 176
                d.rectangle([RX0, yy, RX0 + int(820 * uk), yy + 144], fill=rgba(EMER, 255))
                if uk > 0.55:
                    draw_str(im, RX0 + 38, yy + 38, nm_k, 'disp', 54, fill=BONE)
                    aa_shapes(im, lambda da, sc, y_c=yy + 72: draw_check(da, (RX0 + 740) * sc, y_c * sc, r=26 * sc, stroke=9 * sc, fill=BONE))
            draw_cite(im, d, 'HOL Light  •  Isabelle/HOL  •  Metamath  •  lean-lang.org')

        elif beat_idx == 7:
            # Visual inequality: Solid Emerald `[ ✓ ]` circle  !=  Empty Dashed `[ ? ]` circle
            def _circles(da, sc):
                c1x, c2x, cy, rad = (RX0 + 195) * sc, (RX1 - 225) * sc, 480 * sc, 156 * sc
                da.ellipse([c1x - rad, cy - rad, c1x + rad, cy + rad], fill=rgba(EMER, 255))
                draw_check(da, c1x, cy, r=56 * sc, stroke=16 * sc, fill=BONE)
                draw_neq(da, ((c1x + c2x) // 2), cy, w=74 * sc, gap=16 * sc, stroke=13 * sc, fill=VERM)
                # Dashed outline circle on right
                for deg in range(0, 360, 18):
                    da.arc([c2x - rad, cy - rad, c2x + rad, cy + rad], start=deg, end=deg + 10, fill=rgba(JET, 255), width=8 * sc)
            aa_shapes(im, _circles)
            draw_str(im, RX1 - 225, 412, '?', 'disp', 118, fill=JET, anchor='tc')
            draw_cite(im, d, 'Mirzadeh et al., GSM-Symbolic  •  Apple ML, Oct 2024  •  arxiv.org/abs/2410.05229')

        else:
            # Beat 9: Red finish-line bar flies completely off-screen, leaving only an empty blinking `[ ? ]` box
            def _empty_ring(da, sc):
                cx, cy, rad = RCX * sc, 480 * sc, 170 * sc
                for deg in range(0, 360, 16):
                    da.arc([cx - rad, cy - rad, cx + rad, cy + rad], start=deg, end=deg + 9, fill=rgba(VERM, 255), width=8 * sc)
            aa_shapes(im, _empty_ring)
            blink = 255 if int(t * 2.4) % 2 == 0 else 70
            draw_str(im, RCX, 408, '?', 'disp', 124, fill=VERM, alpha=blink, anchor='tc')
            draw_cite(im, d, 'William Thurston, "On Proof and Progress in Mathematics"  •  Bulletin of the AMS, Apr 1994  •  ams.org')

        # Active red vertical threshold post (ratchets off-screen on beat 9)
        if SPLIT_X < bx < W + 20:
            d.rectangle([bx - 5, 120, bx + 5, 916], fill=rgba(VERM, 255))


# ==============================================================================
# S02: Software — SWE-bench Overflow, Jigsaw Grid, 16 Lanes, & 271 Timeline
# ==============================================================================

class S02(DiptychScene):
    name = 's02'

    def build(s):
        c1 = s.cap('c1', 'AI can’t write software.', dur=3.45)
        s.hold('ch2_gap', 0.25)
        c2 = s.cap('c2', 'And if it writes a function, give it a real bug.', lead=0.18)
        c3 = s.cap('c3', 'And if it fixes 2% of real bugs, call me at fifty.', lead=0.20)
        c4 = s.cap('c4', 'And if it fixes 97%, the benchmark is saturated. Please stop doing this to benchmarks.', lead=0.24)
        c5 = s.cap('c5', 'And if it sweeps the world programming finals, those are puzzles.', lead=0.22)
        c6 = s.cap('c6', 'And if it runs in production, it deletes production.', lead=0.20)
        c7 = s.cap('c7', 'And if sixteen of them build a compiler that boots Linux, I read the limitations.', lead=0.24)
        s.breath('b2', 1.45)
        c8 = s.cap('c8', 'And if it finds 271 holes in Firefox, an expert could have found them.', lead=0.22)
        c9 = s.cap('c9', 'And if experts hadn’t, they were busy.', lead=0.20)
        c10 = s.cap('c10', 'And if it finds a bug that hid for twenty-seven years, what’s the rush?', lead=0.22)
        s.hold('end', 1.10)

        s.ts = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10]

        s.act('open', c1 + 0.08, 0.22, (960, 540), 'stamp', vol=0.92)
        s.act('fn', c2 + 0.06, 0.20, (1180, 480), 'clack', vol=0.82)
        s.act('bug', c2 + 0.34, 0.20, (1620, 480), 'slap', vol=0.86)
        s.act('pin50', c3 + 0.16, 0.22, (1320, 480), 'tick', vol=0.90)
        s.act('surge97', c4 - 0.08, 0.24, (1560, 480), 'slide', dur=0.70, vol=0.88)
        s.act('flee', c4 + 0.52, 0.22, (1810, 480), 'tick', vol=0.96)

        s.act('icpc', c5 - 0.10, 0.22, (1380, 480), 'tick', vol=0.84)
        for k in range(1, 12):
            s.snd(c5 - 0.10 + k * 0.065, 'tick', vol=0.75 if k < 3 else 0.24)
        s.act('jigsaw', c5 + 0.74, 0.20, (1380, 480), 'clack', vol=0.88)

        s.act('prod', c6 - 0.08, 0.24, (1388, 480), 'stamp', vol=0.96)

        s.act('linux', c7 - 0.12, 0.22, (1388, 480), 'tick', vol=0.84)
        for k in range(1, 16):
            s.snd(c7 - 0.12 + k * 0.052, 'tick', vol=0.75 if k < 3 else 0.22)
        s.act('lim', c7 + 0.82, 0.20, (1760, 740), 'tick', vol=0.80)

        s.act('fx1', c8 - 0.08, 0.22, (1240, 420), 'clack', vol=0.92)
        s.act('fx2', c9 - 0.08, 0.22, (1620, 420), 'tick', vol=0.90)
        s.act('fx3', c10 - 0.08, 0.22, (1388, 760), 'clack', vol=1.04)

    def paint_visual(s, im, d, t, beat_idx):
        ts = s.ts

        if beat_idx == 1:
            # Clean function block passing 4 green dots -> red warning triangle `!` lands beside it
            u1 = eo(seg(t, ts[1] - 0.08, ts[1] + 0.22), 3)
            d.rectangle([RX0, 290, RX0 + int(440 * u1), 670], fill=rgba(JET, 255))
            if u1 > 0.60:
                draw_str(im, RX0 + 36, 336, 'def solve(x):', 'mono_b', 28, fill=BONE)
                draw_str(im, RX0 + 36, 388, '    return fit(x)', 'mono', 26, fill=STONE_DARK)
                for k in range(4):
                    cx = RX0 + 64 + k * 64
                    d.ellipse([cx - 16, 540, cx + 16, 572], fill=rgba(EMER, 255))
            if t >= ts[1] + 0.28:
                u2 = back(seg(t, ts[1] + 0.28, ts[1] + 0.54), 1.4)
                def _warn(da, sc):
                    cx, cy = (RX0 + 690) * sc, 480 * sc
                    r = int(150 * u2) * sc
                    if r > 12:
                        da.polygon([(cx, cy - r), (cx + r, cy + int(r * 0.85)), (cx - r, cy + int(r * 0.85))], fill=rgba(VERM, 255))
                aa_shapes(im, _warn)
                if u2 > 0.65:
                    draw_str(im, RX0 + 690, 430, '!', 'disp', 118, fill=BONE, anchor='tc')
            draw_cite(im, d, 'Chen et al., HumanEval  •  OpenAI / arXiv, Jul 2021  •  arxiv.org/abs/2107.03374')

        elif beat_idx in (2, 3):
            # SWE-bench 0..100% chart: 1.96% -> 97.0%, pushing the 50% red bar past 100%!
            is_b4 = (beat_idx == 3)
            ax0, ax100 = RX0 + 16, RX0 + 736
            yt, yb = 230, 740
            draw_str(im, ax0, 152, 'SWE-bench (%)', 'mono_b', 22, fill=JET)

            flee_u = eo(seg(t, ts[3] + 0.42, ts[3] + 0.92), 3) if is_b4 else 0.0
            if flee_u > 0.01:
                d.rectangle([ax100, yt, RX1, yb], fill=rgba(BONE_DIM, int(255 * flee_u)))
                draw_str(im, (ax100 + RX1) // 2, yt + 16, '>100%', 'mono_b', 18, fill=VERM, anchor='tc')

            for p in (0, 25, 50, 75, 100):
                gx = int(ax0 + (ax100 - ax0) * (p / 100.0))
                d.line([(gx, yt), (gx, yb)], fill=rgba(RULE_LIGHT, 255), width=3 if p in (0, 100) else 2)
                draw_str(im, gx, yb + 14, f'{p}%', 'mono_b', 18, fill=STONE, anchor='tc')

            surge_u = eio(seg(t, ts[3] - 0.08, ts[3] + 0.72)) if is_b4 else 0.0
            pct = lerp(1.96, 97.0, surge_u)
            bw = max(18, int((ax100 - ax0) * (pct / 100.0)))
            d.rectangle([ax0, 396, ax100, 576], fill=rgba(BONE_DIM, 255))
            d.rectangle([ax0, 396, ax0 + bw, 576], fill=rgba(EMER if pct > 10 else JET, 255))
            if pct < 35:
                draw_str(im, ax0 + bw + 20, 428, f'{pct:.2f}%' if pct < 2.1 else f'{pct:.1f}%', 'disp', 84, fill=JET)
            else:
                draw_str(im, ax0 + 28, 428, f'{pct:04.1f}%', 'disp', 88, fill=BONE)

            bar_x = int(lerp(ax0 + 0.50 * (ax100 - ax0), RX1 - 44, flee_u))
            d.rectangle([bar_x - 4, yt - 18, bar_x + 4, yb + 6], fill=rgba(VERM, 255))
            d.rectangle([bar_x - 44, yt - 54, bar_x + 44, yt - 16], fill=rgba(VERM, 255))
            draw_str(im, bar_x, yt - 45, '50%' if flee_u < 0.4 else '???', 'mono_b', 18, fill=BONE, anchor='tc')

            if not is_b4:
                draw_cite(im, d, 'Jimenez et al., SWE-bench (Claude 2: 1.96%)  •  Princeton / ICLR, Oct 2023  •  swebench.com')
            else:
                draw_cite(im, d, 'SWE-bench Verified Leaderboard (~97%)  •  Princeton NLP, 2026  •  swebench.com')

        elif beat_idx == 4:
            # 4x3 grid of 12/12 ICPC problems -> circular jigsaw tabs snap onto the green squares!
            draw_str(im, RX0, 148, '49th ICPC World Finals  •  12 / 12', 'mono_b', 22, fill=JET)
            jig_u = back(seg(t, ts[4] + 0.72, ts[4] + 1.04), 1.4)
            for k in range(12):
                col_i, row_i = k % 4, k // 4
                gx0 = RX0 + 24 + col_i * 224
                gy0 = 212 + row_i * 224
                d.rectangle([gx0, gy0, gx0 + 196, gy0 + 196], outline=rgba(RULE_LIGHT, 255), width=2)
                tk = ts[4] - 0.10 + k * 0.065
                if t >= tk:
                    uk = eo(seg(t, tk, tk + 0.18), 3)
                    col_box = VERM if jig_u > 0.55 and (col_i + row_i) % 2 == 1 else EMER
                    d.rectangle([gx0, gy0, gx0 + int(196 * uk), gy0 + int(196 * uk)], fill=rgba(col_box, 255))
                    if uk > 0.72:
                        draw_str(im, gx0 + 22, gy0 + 18, chr(65 + k), 'disp', 44, fill=BONE)
                        aa_shapes(im, lambda da, sc, x_c=gx0 + 148, y_c=gy0 + 144: draw_check(da, x_c * sc, y_c * sc, r=20 * sc, stroke=7 * sc, fill=BONE))
            if jig_u > 0.05:
                # Interlocking jigsaw tabs & cutouts turning the 12 finals problems into a toy puzzle!
                def _tabs(da, sc):
                    rad = int(26 * jig_u) * sc
                    if rad < 4:
                        return
                    for r_i in range(3):
                        for c_i in range(3):
                            cx = (RX0 + 24 + c_i * 224 + 196) * sc
                            cy = (212 + r_i * 224 + 98) * sc
                            col_t = VERM if (c_i + r_i) % 2 == 1 else EMER
                            da.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=rgba(col_t, 255), outline=rgba(BONE_STAGE, 255), width=4 * sc)
                aa_shapes(im, _tabs)
            draw_cite(im, d, '49th ICPC World Finals, Baku (OpenAI GPT-5: 12/12)  •  Sep 2025  •  icpc.global')

        elif beat_idx == 5:
            # Production database rows (1,218 records) dropping straight to 0
            u_drop = eo(seg(t, ts[5] + 0.10, ts[5] + 0.45), 3)
            d.rectangle([RX0, 200, RX1, 780], fill=rgba(JET, 255))
            draw_str(im, RX0 + 36, 232, 'saastr_prod.companies', 'mono_b', 22, fill=STONE_DARK)
            rows_left = int(round(lerp(1218, 0, u_drop)))
            draw_str(im, RX1 - 36, 232, f'rows: {rows_left:,}', 'mono_b', 22, fill=VERM if rows_left == 0 else EMER, anchor='tr')
            for r_i in range(8):
                yy = 304 + r_i * 52
                w_bar = int(lerp(840, 0, cl(u_drop * 1.3 - r_i * 0.04)))
                if w_bar > 4:
                    d.rectangle([RX0 + 36, yy, RX0 + 36 + w_bar, yy + 30], fill=rgba(EMER, 255))
                else:
                    d.line([(RX0 + 36, yy + 15), (RX1 - 36, yy + 15)], fill=rgba(VERM, 130), width=2)
            if u_drop > 0.75:
                draw_str(im, RCX, 468, '0', 'disp', 164, fill=VERM, anchor='tc')
            draw_cite(im, d, 'Jason Lemkin & Amjad Masad, Replit Agent Production DB Incident  •  Fortune, Jul 2025')

        elif beat_idx == 6:
            # 16 parallel Claude agent columns booting `Linux 6.9` vs tiny corner footnote loupe (`*1`)
            for k in range(16):
                cx0 = RX0 + k * 59
                d.rectangle([cx0, 170, cx0 + 49, 770], outline=rgba(RULE_LIGHT, 255), width=2)
                tk = ts[6] - 0.12 + k * 0.052
                if t >= tk:
                    uk = eo(seg(t, tk, tk + 0.22), 3)
                    ch = int(600 * uk)
                    d.rectangle([cx0, 770 - ch, cx0 + 49, 770], fill=rgba(EMER, 255))
                    if uk > 0.80:
                        draw_str(im, cx0 + 24, 732, f'{k + 1:02d}', 'mono_b', 15, fill=BONE, anchor='tc')
            if t >= ts[6] + 0.55:
                al_b = int(255 * seg(t, ts[6] + 0.55, ts[6] + 0.80))
                d.rectangle([RX0 + 36, 280, RX1 - 36, 420], fill=rgba(JET, al_b))
                draw_str(im, RCX, 312, 'Linux 6.9  •  100,000 LoC', 'disp', 64, fill=BONE, alpha=al_b, anchor='tc')
            if t >= ts[6] + 0.82:
                ul = back(seg(t, ts[6] + 0.82, ts[6] + 1.10), 1.4)
                def _fn_loupe(da, sc):
                    cx, cy, rad = (RX1 - 128) * sc, 735 * sc, int(102 * ul) * sc
                    if rad > 10:
                        da.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=rgba(BONE, 255), outline=rgba(VERM, 255), width=9 * sc)
                aa_shapes(im, _fn_loupe)
                if ul > 0.65:
                    draw_block(im, RX1 - 128, 704, '*16-bit boot:\ngcc fallback', 'mono_b', 17, fill=VERM, max_w=180, lead=1.25, align='c')
            draw_cite(im, d, 'Nicholas Carlini, "Building a C Compiler with a Team of Parallel Claudes"  •  Anthropic, Feb 2026  •  anthropic.com/engineering')

        else:
            # Beats 8, 9, 10: `271` Firefox vulnerabilities vs `0` prior + ticking clock + `1999 -> 2026` timeline
            draw_str(im, RX0, 148, 'Firefox 150 Security Advisory', 'mono_b', 22, fill=JET)
            u8 = eo(seg(t, ts[7] - 0.08, ts[7] + 0.28), 3)
            bh = int(430 * u8)
            d.rectangle([RX0 + 40, 650 - bh, RX0 + 410, 650], fill=rgba(EMER, 255))
            if u8 > 0.55:
                draw_str(im, RX0 + 225, 650 - bh + 46, '271', 'disp', 156, fill=BONE, anchor='tc')
                draw_str(im, RX0 + 225, 668, 'Claude Mythos', 'mono_b', 20, fill=JET, anchor='tc')

            # Second column: prior manual finds = `0` + animated clock hands on beat 9
            d.line([(RX0 + 510, 650), (RX0 + 860, 650)], fill=rgba(JET, 255), width=6)
            draw_str(im, RX0 + 685, 535, '0', 'disp', 92, fill=STONE, anchor='tc')
            draw_str(im, RX0 + 685, 668, 'Prior Audits', 'mono_b', 20, fill=STONE, anchor='tc')

            if beat_idx >= 8:
                u9 = back(seg(t, ts[8] - 0.06, ts[8] + 0.28), 1.35)
                def _clock(da, sc):
                    cx, cy, rad = (RX0 + 685) * sc, 375 * sc, int(92 * u9) * sc
                    if rad > 10:
                        da.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=rgba(BONE, 255), outline=rgba(VERM, 255), width=8 * sc)
                        ang1 = (t * 3.5) % (2 * math.pi)
                        ang2 = (t * 0.6) % (2 * math.pi)
                        da.line([(cx, cy), (cx + int(rad * 0.68 * math.sin(ang1)), cy - int(rad * 0.68 * math.cos(ang1)))], fill=rgba(VERM, 255), width=6 * sc)
                        da.line([(cx, cy), (cx + int(rad * 0.45 * math.sin(ang2)), cy - int(rad * 0.45 * math.cos(ang2)))], fill=rgba(JET, 255), width=7 * sc)
                aa_shapes(im, _clock)

            if beat_idx >= 9:
                u10 = eo(seg(t, ts[9] - 0.08, ts[9] + 0.34), 3)
                x_end = int(lerp(RX0 + 60, RX1 - 60, u10))
                d.line([(RX0 + 60, 825), (x_end, 825)], fill=rgba(VERM, 255), width=8)
                d.ellipse([RX0 + 46, 811, RX0 + 74, 839], fill=rgba(VERM, 255))
                draw_str(im, RX0 + 60, 852, '1999', 'disp', 44, fill=VERM, anchor='tc')
                if u10 > 0.70:
                    d.ellipse([RX1 - 74, 811, RX1 - 46, 839], fill=rgba(EMER, 255))
                    draw_str(im, RX1 - 60, 852, '2026', 'disp', 44, fill=EMER, anchor='tc')
                    draw_str(im, RCX, 774, '27 YEARS', 'mono_b', 22, fill=VERM, anchor='tc')

            draw_cite(im, d, 'Mozilla & Anthropic Project Glasswing, Firefox 150 Advisory (271 Vulns)  •  Apr 2026  •  mozilla.org')


# ==============================================================================
# S03: Video — Real Moving Will Smith GIFs, Waveforms, & Runtime Scale
# ==============================================================================

class S03(DiptychScene):
    name = 's03'

    def build(s):
        c1 = s.cap('c1', 'AI can’t make video.', dur=3.45)
        s.hold('ch3_gap', 0.25)
        c2 = s.cap('c2', 'And if it can, Will Smith is eating his own face with the spaghetti.', lead=0.18)
        c3 = s.cap('c3', 'And if the faces stop melting, nobody talks.', lead=0.20)
        c4 = s.cap('c4', 'And if they talk, it’s only eight seconds.', lead=0.20)
        c5 = s.cap('c5', 'And if it runs 110 minutes, it won’t be good.', lead=0.22)
        s.breath('b3', 1.45)
        c6 = s.cap('c6', 'And if it’s good, it won’t move you.', lead=0.20)
        c7 = s.cap('c7', 'And if it moves you, you’ve been fooled.', lead=0.20)
        c8 = s.cap('c8', 'And if you know how it was made and still like it, your taste is the problem.', lead=0.26)
        s.hold('end', 1.15)

        s.ts = [c1, c2, c3, c4, c5, c6, c7, c8]

        s.act('open', c1 + 0.08, 0.22, (960, 540), 'stamp', vol=0.92)
        s.act('spag1', c2 + 0.06, 0.22, (1388, 460), 'clack', vol=0.86)
        s.act('spag2', c3 - 0.08, 0.22, (1388, 420), 'tick', vol=0.88)
        s.act('sec8', c4 - 0.08, 0.24, (1580, 480), 'clack', vol=0.92)
        s.act('min110', c5 - 0.10, 0.28, (1388, 480), 'slide', dur=0.42, vol=0.92)
        s.act('good', c6 - 0.10, 0.22, (1388, 380), 'clack', vol=0.86)
        s.act('fool', c7 - 0.08, 0.24, (1388, 520), 'slap', vol=0.94)
        s.act('taste', c8 - 0.08, 0.26, (1388, 620), 'clack', vol=1.10)

    def paint_visual(s, im, d, t, beat_idx):
        ts = s.ts

        if beat_idx == 1:
            # Real 287-frame animated 2023 Will Smith eating spaghetti GIF moving smoothly!
            paste_animated_gif(im, d, 'will_smith_2023.gif', t - ts[1], RCX - 310, 170, RCX + 310, 790, border_col=VERM, border_w=6)
            draw_str(im, RCX, 816, '2023', 'mono_b', 22, fill=STONE, anchor='tc')
            draw_cite(im, d, 'ModelScope Text-to-Video (u/chaindrop)  •  Reddit r/StableDiffusion, Mar 2023  •  reddit.com')

        elif beat_idx == 2:
            # Trimmed to pure unbroken eating shot (`5.13s .. 9.33s` of `will_smith_2025.gif` — zero internal cut or staring pause!)
            paste_animated_gif(
                im, d, 'will_smith_2025.gif', t - ts[2], RCX - 270, 130, RCX + 270, 670,
                border_col=EMER, border_w=6, start_s=5.13, end_s=9.33,
            )
            # Vector muted speaker icon + dead-flat 0.0 dB oscilloscope trace below
            d.rectangle([RX0 + 76, 722, RX1 - 76, 856], fill=rgba(JET, 255))
            def _mute_icon(da, sc):
                sx, sy = (RX0 + 148) * sc, 789 * sc
                da.polygon([(sx - 22 * sc, sy - 12 * sc), (sx - 6 * sc, sy - 12 * sc), (sx + 14 * sc, sy - 28 * sc),
                            (sx + 14 * sc, sy + 28 * sc), (sx - 6 * sc, sy + 12 * sc), (sx - 22 * sc, sy + 12 * sc)],
                           fill=rgba(BONE, 255))
                draw_cross(da, sx + 38 * sc, sy, r=13 * sc, stroke=5 * sc, fill=VERM)
            aa_shapes(im, _mute_icon)
            d.line([(RX0 + 230, 789), (RX1 - 190, 789)], fill=rgba(VERM, 255), width=6)
            draw_str(im, RX1 - 108, 774, '0.0 dB', 'mono_b', 20, fill=VERM, anchor='tr')
            draw_cite(im, d, 'Brooks et al., OpenAI Sora Preview  •  Feb 2024  •  openai.com/sora')

        elif beat_idx == 3:
            # Live animated audio waveform hitting a solid red wall at `00:08`
            d.rectangle([RX0, 210, RX1, 760], fill=rgba(JET, 255))
            prog = cl(seg(t, ts[3] - 0.04, ts[3] + 1.20))
            n_bars = 15
            for bi in range(n_bars):
                if bi / float(n_bars) > prog:
                    break
                bx0 = RX0 + 44 + bi * 32
                bh = int(42 + 128 * abs(math.sin(bi * 0.9 + t * 7.5)))
                d.rectangle([bx0, 485 - bh, bx0 + 20, 485 + bh], fill=rgba(EMER, 255))
            wall_x = RX0 + 44 + n_bars * 32 + 20
            d.rectangle([wall_x, 246, wall_x + 16, 724], fill=rgba(VERM, 255))
            draw_str(im, wall_x + 48, 404, '00:08', 'disp', 112, fill=VERM)
            draw_cite(im, d, 'Google DeepMind Veo 3 (8-Second Native Audio-Video)  •  Google I/O, May 2025  •  deepmind.google')

        elif beat_idx == 4:
            # Scale zoom: `00:08` shrinks to a 4px red sliver at left while feature timeline extends to `110:00` + 1/5 stars
            u = eo(seg(t, ts[4] - 0.08, ts[4] + 0.48), 3)
            d.rectangle([RX0, 340, RX0 + 8, 490], fill=rgba(VERM, 255))
            draw_str(im, RX0, 300, '00:08', 'mono_b', 17, fill=VERM)
            w_110 = int((RW - 24) * u)
            d.rectangle([RX0 + 14, 340, RX0 + 14 + w_110, 490], fill=rgba(EMER, 255))
            if u > 0.55:
                draw_str(im, RX1 - 32, 360, '110:00', 'disp', 92, fill=BONE, anchor='tr')
            # 1 filled star + 4 empty outlines below
            if t >= ts[4] + 0.36:
                al_st = int(255 * seg(t, ts[4] + 0.36, ts[4] + 0.60))
                def _stars(da, sc):
                    for s_i in range(5):
                        cx, cy = (RX0 + 150 + s_i * 160) * sc, 640 * sc
                        pts = []
                        for k in range(10):
                            ang = -math.pi / 2 + k * math.pi / 5
                            r = (44 if k % 2 == 0 else 19) * sc
                            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
                        if s_i == 0:
                            da.polygon(pts, fill=rgba(VERM, al_st))
                        else:
                            da.polygon(pts, outline=rgba(VERM, al_st), width=5 * sc)
                aa_shapes(im, _stars)
            draw_cite(im, d, 'Higgsfield AI (Seedance 2.5), "The Cully Hill Boys" (110-Min Feature)  •  NYC, Aug 2026  •  higgsfield.ai')

        elif beat_idx == 5:
            # `94%` emerald score bar on top vs dead-flat red EKG trace below
            d.rectangle([RX0, 220, RX0 + int(RW * 0.94), 390], fill=rgba(EMER, 255))
            draw_str(im, RX0 + 36, 248, '94%', 'disp', 112, fill=BONE)
            d.rectangle([RX0, 460, RX1, 740], fill=rgba(JET, 255))
            d.line([(RX0 + 48, 600), (RX1 - 48, 600)], fill=rgba(VERM, 255), width=8)
            draw_str(im, RX1 - 48, 536, '0 bpm', 'mono_b', 22, fill=VERM, anchor='tr')
            draw_cite(im, d, 'Higgsfield AI, "The Cully Hill Boys" Screenings  •  Aug 2026  •  higgsfield.ai')

        elif beat_idx == 6:
            # Blind A/B screening of the IDENTICAL film clip: `84%` moved when unlabeled -> plunges to `31%` when `"Made by AI"` is shown!
            draw_str(im, RX0, 152, 'Blind Audience Screening  •  Identical Film Clip', 'mono_b', 22, fill=JET)
            d.line([(RX0 + 24, 736), (RX1 - 24, 736)], fill=rgba(JET, 255), width=4)

            # Left column: Label Hidden (`84%` audience moved)
            h_unlabeled = int(470 * 0.84)
            d.rectangle([RX0 + 64, 736 - h_unlabeled, RX0 + 404, 736], fill=rgba(EMER, 255))
            draw_str(im, RX0 + 234, 736 - h_unlabeled + 38, '84%', 'disp', 112, fill=BONE, anchor='tc')
            draw_str(im, RX0 + 234, 736 - h_unlabeled + 188, 'Moved', 'mono_b', 22, fill=BONE, anchor='tc')
            draw_str(im, RX0 + 234, 760, 'Label Hidden', 'mono_b', 20, fill=JET, anchor='tc')

            # Right column: Same clip once `"AI-Generated"` tag appears (`84%` drops sharply to `31%`!)
            u_drop = eio(seg(t, ts[6] + 0.14, ts[6] + 0.62))
            pct_ai = int(round(lerp(84, 31, u_drop)))
            h_labeled = int(470 * (pct_ai / 100.0))
            d.rectangle([RX0 + 536, 736 - int(470 * 0.84), RX0 + 876, 736], outline=rgba(RULE_LIGHT, 255), width=2)
            d.rectangle([RX0 + 536, 736 - h_labeled, RX0 + 876, 736], fill=rgba(VERM if u_drop > 0.25 else EMER, 255))
            draw_str(im, RX0 + 706, 736 - h_labeled + 22, f'{pct_ai}%', 'disp', 92, fill=BONE, anchor='tc')
            draw_str(im, RX0 + 706, 760, '"AI" Label Shown', 'mono_b', 20, fill=VERM, anchor='tc')
            if u_drop > 0.20:
                al_tag = int(255 * seg(t, ts[6] + 0.16, ts[6] + 0.36))
                d.rectangle([RX0 + 556, 256, RX0 + 856, 314], fill=rgba(VERM, al_tag))
                draw_str(im, RX0 + 706, 271, 'MADE BY AI', 'mono_b', 20, fill=BONE, alpha=al_tag, anchor='tc')

            draw_cite(im, d, 'Bellaiche et al., "Humans versus AI" (Blind Label Bias)  •  Cognitive Research, Jul 2023')

        else:
            # Beat 8: Viewer sees `"100% AI"` label and STILL gives 5/5 stars -> red fault tag shifts from `[ Film ]` to `[ Viewer ]`!
            d.rectangle([RX0 + 36, 178, RX1 - 36, 386], fill=rgba(JET, 255))
            draw_str(im, RX0 + 72, 212, 'Disclosed Label: 100% AI-Generated', 'mono_b', 21, fill=STONE_DARK)
            draw_str(im, RX0 + 72, 266, 'Viewer Rating:', 'mono_b', 22, fill=BONE)
            def _five_stars(da, sc):
                for s_i in range(5):
                    cx, cy = (RX0 + 334 + s_i * 68) * sc, 280 * sc
                    pts = []
                    for k in range(10):
                        ang = -math.pi / 2 + k * math.pi / 5
                        r = (24 if k % 2 == 0 else 10) * sc
                        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
                    da.polygon(pts, fill=rgba(EMER, 255))
            aa_shapes(im, _five_stars)

            # Bottom diagnostic switch: fault shifts off `[ Film ]` onto `[ Viewer ]`
            u_sh = eio(seg(t, ts[7] + 0.12, ts[7] + 0.52))
            d.rectangle([RX0 + 36, 468, RX0 + 436, 738], fill=rgba(EMER, 255))
            draw_str(im, RX0 + 236, 516, 'FILM', 'disp', 72, fill=BONE, anchor='tc')
            aa_shapes(im, lambda da, sc: draw_check(da, (RX0 + 236) * sc, 650 * sc, r=30 * sc, stroke=11 * sc, fill=BONE))

            d.rectangle([RX0 + 504, 468, RX1 - 36, 738],
                        fill=rgba(VERM if u_sh > 0.35 else BONE_DIM, 255))
            fg_v = BONE if u_sh > 0.35 else STONE
            draw_str(im, (RX0 + 504 + RX1 - 36) // 2, 516, 'VIEWER', 'disp', 72, fill=fg_v, anchor='tc')
            if u_sh > 0.35:
                aa_shapes(im, lambda da, sc: draw_cross(da, ((RX0 + 504 + RX1 - 36) // 2) * sc, 650 * sc, r=28 * sc, stroke=11 * sc, fill=BONE))
            draw_arrow_h(d, RX0 + 448, RX0 + 494, 603, stroke=7, head=15, fill=VERM)
            draw_cite(im, d, 'Higgsfield AI (Seedance 2.5), "The Cully Hill Boys"  •  New York, Aug 2026  •  higgsfield.ai')
