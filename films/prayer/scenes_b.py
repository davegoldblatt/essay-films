"""Scenes S04, S05, S06, S07 for `films/prayer` ("The AI Skeptic's Prayer", v3 Diptych).

  - Standalone naked title slides (`"AI can’t drive."`, `"AI can’t discover anything."`, `"AI is just a tool."`).
  - Left pane (`0..856`): pure cumulative essay verse, zero commentary or badges.
  - Right pane (`856..1920`): pure silent visualizations, exact x-height optical strikethroughs (`getbbox('x')`)
    on the Gary Marcus & Yann LeCun dated quote cards, and unmarked bibliographic citations at bottom-right.
"""
import math
from poster import *


# ==============================================================================
# S04: Driving — 15-City Quarantine, Neptune Blizzard, & 1-Block Footsteps
# ==============================================================================

CITY_CODES = (
    'PHX', 'SF', 'LA', 'ATX', 'ATL',
    'MIA', 'SEA', 'DEN', 'DAL', 'BOS',
    'LAS', 'BNA', 'DFW', 'SAN', 'MCO',
)


class S04(DiptychScene):
    name = 's04'

    def build(s):
        c1 = s.cap('c1', 'AI can’t drive.', dur=3.45)
        s.hold('ch4_gap', 0.25)
        c2 = s.cap('c2', 'And if it can, it’s only Phoenix.', lead=0.18)
        c3 = s.cap('c3', 'And if it’s fifteen cities, it’s only those cities.', lead=0.22)
        c4 = s.cap('c4', 'And if it gives half a million rides a week, it has never driven me through a blizzard on Neptune.', lead=0.24)
        c5 = s.cap('c5', 'And if my house is in one of those cities, I have it drop me a block away.', lead=0.24)
        s.hold('end', 1.15)

        s.ts = [c1, c2, c3, c4, c5]

        s.act('open', c1 + 0.08, 0.22, (960, 540), 'stamp', vol=0.92)
        s.act('phx', c2 + 0.06, 0.22, (1010, 310), 'clack', vol=0.86)
        s.act('box1', c2 + 0.34, 0.20, (1010, 310), 'tick', vol=0.90)

        s.act('cities', c3 - 0.10, 0.22, (1388, 480), 'tick', vol=0.84)
        for k in range(1, 14):
            s.snd(c3 - 0.10 + k * 0.055, 'tick', vol=0.75 if k < 3 else 0.23)
        s.act('box15', c3 + 0.72, 0.22, (1388, 480), 'slide', dur=0.35, vol=0.86)

        s.act('rides', c4 - 0.10, 0.22, (1388, 300), 'clack', vol=0.86)
        s.act('nep', c4 + 0.26, 0.22, (1388, 640), 'slap', vol=0.90)

        s.act('car', c5 - 0.10, 0.24, (1240, 740), 'slide', dur=0.50, vol=0.82)
        for k in range(9):
            s.snd(c5 + 0.45 + k * 0.11, 'tick', vol=0.75 if k < 3 else 0.27)

    def paint_visual(s, im, d, t, beat_idx):
        ts = s.ts

        if beat_idx in (1, 2):
            # 5x3 grid of 15 U.S. metro squares + expanding red quarantine perimeter
            is_b3 = (beat_idx == 2)
            gx_base, gy_base = RX0 + 22, 238
            cw, ch, gap_x, gap_y = 164, 164, 20, 20
            for idx, code in enumerate(CITY_CODES):
                col_i, row_i = idx % 5, idx // 5
                x0 = gx_base + col_i * (cw + gap_x)
                y0 = gy_base + row_i * (ch + gap_y)
                if idx == 0:
                    d.rectangle([x0, y0, x0 + cw, y0 + ch], fill=rgba(EMER, 255))
                    draw_str(im, x0 + cw // 2, y0 + 54, code, 'disp', 46, fill=BONE, anchor='tc')
                elif is_b3 and t >= ts[2] - 0.10 + (idx - 1) * 0.055:
                    uk = eo(seg(t, ts[2] - 0.10 + (idx - 1) * 0.055, ts[2] + 0.08 + (idx - 1) * 0.055), 3)
                    d.rectangle([x0, y0, x0 + int(cw * uk), y0 + ch], fill=rgba(EMER, 255))
                    if uk > 0.72:
                        draw_str(im, x0 + cw // 2, y0 + 54, code, 'disp', 44, fill=BONE, anchor='tc')
                else:
                    d.rectangle([x0, y0, x0 + cw, y0 + ch], outline=rgba(RULE_LIGHT, 255), width=2)

            u_box = eo(seg(t, ts[2] + 0.65, ts[2] + 0.98), 3) if is_b3 else 0.0
            bx1 = int(lerp(gx_base + cw + 10, gx_base + 5 * cw + 4 * gap_x + 10, u_box))
            by1 = int(lerp(gy_base + ch + 10, gy_base + 3 * ch + 2 * gap_y + 10, u_box))
            if t >= ts[1] + 0.22:
                d.rectangle([gx_base - 10, gy_base - 10, bx1, by1], outline=rgba(VERM, 255), width=8)

            if not is_b3:
                draw_cite(im, d, 'Waymo One Public Driverless Launch, Metro Phoenix  •  Oct 2020  •  waymo.com')
            else:
                draw_cite(im, d, 'Waymo Commercial Autonomous Operations (15 U.S. Cities)  •  TechCrunch, 2026  •  waymo.com')

        elif beat_idx == 3:
            # Top emerald odometer `500,000 / wk` vs bottom dark astronomical Neptune (`-214°C`) blizzard diagram
            d.rectangle([RX0, 165, RX1, 385], fill=rgba(EMER, 255))
            draw_str(im, RCX, 198, '500,000 / wk', 'disp', 124, fill=BONE, anchor='tc')

            if t >= ts[3] + 0.18:
                u_n = eo(seg(t, ts[3] + 0.18, ts[3] + 0.46), 3)
                d.rectangle([RX0, 425, RX0 + int(RW * u_n), 875], fill=rgba(JET, 255))
                if u_n > 0.65:
                    draw_str(im, RX0 + 36, 458, 'Neptune  •  -214 C', 'mono_b', 22, fill=STONE_DARK)
                    def _neptune(da, sc):
                        cx, cy = RCX * sc, 655 * sc
                        da.ellipse([cx - 118 * sc, cy - 118 * sc, cx + 118 * sc, cy + 118 * sc], fill=rgba(VERM, 255))
                        da.arc([cx - 224 * sc, cy - 52 * sc, cx + 224 * sc, cy + 52 * sc],
                               start=345, end=195, fill=rgba(BONE, 255), width=9 * sc)
                        drift = int((t * 140) % 90)
                        for s_i in range(-2, 3):
                            yy = cy + s_i * 38 * sc
                            da.line([((RX0 + 50 + drift) * sc, yy - 24 * sc), ((RX1 - 140 + drift) * sc, yy + 24 * sc)],
                                    fill=rgba(BONE, 210), width=5 * sc)
                    aa_shapes(im, _neptune)
                    draw_str(im, RX1 - 36, 814, '0 rides', 'mono_b', 22, fill=VERM, anchor='tr')
            draw_cite(im, d, 'Waymo Milestone: 500,000 Paid Weekly Autonomous Rides  •  TechCrunch, 2026  •  waymo.com')

        else:
            # Beat 5: Pure architectural 2-block intersection — emerald car halts 1 block early, 9 red footsteps sneak to house icon
            d.rectangle([RX0, 290, RX0 + 380, 680], fill=rgba(JET, 255))
            d.rectangle([RX0 + 510, 290, RX1, 680], fill=rgba(JET, 255))

            # Vector house silhouette on the far upper-right edge of the second block
            def _house(da, sc):
                hx, hy = (RX1 - 110) * sc, 210 * sc
                da.polygon([(hx - 54 * sc, hy), (hx + 54 * sc, hy), (hx, hy - 48 * sc)], fill=rgba(VERM, 255))
                da.rectangle([hx - 40 * sc, hy, hx + 40 * sc, hy + 58 * sc], fill=rgba(VERM, 255))
                da.rectangle([hx - 11 * sc, hy + 24 * sc, hx + 11 * sc, hy + 58 * sc], fill=rgba(BONE, 255))
            aa_shapes(im, _house)

            # Bottom avenue centerline dashes
            for rx in range(RX0 + 12, RX1 - 20, 86):
                d.rectangle([rx, 756, rx + 46, 764], fill=rgba(RULE_LIGHT, 255))

            # Emerald autonomous vehicle glides in and stops cleanly 1 block early
            u_car = eio(seg(t, ts[4] - 0.10, ts[4] + 0.44))
            car_x = int(lerp(RX0 + 16, RX0 + 235, u_car))
            d.rounded_rectangle([car_x, 720, car_x + 138, 800], radius=12, fill=rgba(EMER, 255))
            d.ellipse([car_x + 22, 792, car_x + 48, 818], fill=rgba(JET, 255))
            d.ellipse([car_x + 90, 792, car_x + 116, 818], fill=rgba(JET, 255))

            # 9 red footsteps pattering around the corner up to the house icon
            steps_xy = [
                (RX0 + 412, 748), (RX0 + 445, 696), (RX0 + 445, 618), (RX0 + 445, 540), (RX0 + 445, 462),
                (RX0 + 445, 384), (RX0 + 445, 306), (RX0 + 525, 240), (RX0 + 670, 240), (RX0 + 775, 240),
            ]
            for k, (sx, sy) in enumerate(steps_xy[:9]):
                tk = ts[4] + 0.45 + k * 0.11
                if t >= tk:
                    d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=rgba(VERM, 255))

            draw_cite(im, d, 'Waymo One Urban Dispatch (15 U.S. Cities)  •  2026  •  waymo.com')


# ==============================================================================
# S05: Discovery — Converging Double-Bind Circuit & Two Wet-Lab Assays
# ==============================================================================

class S05(DiptychScene):
    name = 's05'

    def build(s):
        c1 = s.cap('c1', 'AI can’t discover anything.', dur=3.45)
        s.hold('ch5_gap', 0.25)
        c2 = s.cap('c2', 'And if the idea is familiar, it copied.', lead=0.18)
        c3 = s.cap('c3', 'And if the idea is unfamiliar, it hallucinated.', lead=0.20)
        c4 = s.cap('c4', 'And if its proteins bind in two laboratories, humans held the pipettes.', lead=0.22)
        s.breath('b5', 1.45)
        c5 = s.cap('c5', 'And if humans held the pipettes, how many people does it take to do something nobody did?', lead=0.24)
        c6 = s.cap('c6', 'And if it helps scientists without replacing them, what was the point?', lead=0.22)
        c7 = s.cap('c7', 'And if it does replace them, how dare you?', lead=0.24)
        s.hold('end', 1.15)

        s.ts = [c1, c2, c3, c4, c5, c6, c7]

        s.act('open', c1 + 0.08, 0.22, (960, 540), 'stamp', vol=0.92)
        s.act('fam', c2 + 0.06, 0.22, (1388, 340), 'tick', vol=0.88)
        s.act('unfam', c3 - 0.08, 0.22, (1388, 640), 'clack', vol=0.92)
        s.act('labs', c4 - 0.10, 0.22, (1260, 480), 'clack', vol=0.86)
        s.act('pip', c4 + 0.28, 0.20, (1640, 320), 'tick', vol=0.88)
        s.act('zero', c5 - 0.10, 0.24, (1388, 480), 'stamp', vol=0.94)
        s.act('help', c6 - 0.08, 0.22, (1388, 380), 'tick', vol=0.88)
        s.act('dare', c7 - 0.08, 0.26, (1388, 620), 'clack', vol=1.14)

    def paint_visual(s, im, d, t, beat_idx):
        ts = s.ts

        if beat_idx in (1, 2):
            # Pure visual logic circuit: single origin splits into `=` (top) and `!=` (bottom), BOTH routing into one red `[ X ]`
            is_b3 = (beat_idx == 2)
            def _circuit(da, sc):
                ox, oy = (RX0 + 80) * sc, 490 * sc
                da.ellipse([ox - 48 * sc, oy - 48 * sc, ox + 48 * sc, oy + 48 * sc], fill=rgba(JET, 255))
                # Split conduits
                da.line([(ox + 48 * sc, oy), ((RX0 + 210) * sc, oy)], fill=rgba(JET, 255), width=8 * sc)
                da.line([((RX0 + 210) * sc, 320 * sc), ((RX0 + 210) * sc, 660 * sc)], fill=rgba(JET, 255), width=8 * sc)

                # Top gate (`=` familiar) -> curves into central red `[ X ]`
                da.line([((RX0 + 210) * sc, 320 * sc), ((RX0 + 340) * sc, 320 * sc)], fill=rgba(JET, 255), width=8 * sc)
                da.rectangle([(RX0 + 340) * sc, 250 * sc, (RX0 + 520) * sc, 390 * sc], fill=rgba(BONE, 255), outline=rgba(JET, 255), width=5 * sc)
                da.line([((RX0 + 395) * sc, 306 * sc), ((RX0 + 465) * sc, 306 * sc)], fill=rgba(JET, 255), width=9 * sc)
                da.line([((RX0 + 395) * sc, 334 * sc), ((RX0 + 465) * sc, 334 * sc)], fill=rgba(JET, 255), width=9 * sc)
                da.line([((RX0 + 520) * sc, 320 * sc), ((RX0 + 650) * sc, 320 * sc), ((RX0 + 650) * sc, 490 * sc), ((RX0 + 735) * sc, 490 * sc)],
                        fill=rgba(VERM, 255), width=8 * sc)

                # Bottom gate (`!=` unfamiliar) -> ALSO curves into the EXACT same red `[ X ]`!
                col_b = JET if is_b3 else RULE_LIGHT
                da.line([((RX0 + 210) * sc, 660 * sc), ((RX0 + 340) * sc, 660 * sc)], fill=rgba(col_b, 255), width=8 * sc)
                da.rectangle([(RX0 + 340) * sc, 590 * sc, (RX0 + 520) * sc, 730 * sc], fill=rgba(BONE, 255), outline=rgba(col_b, 255), width=5 * sc)
                draw_neq(da, (RX0 + 430) * sc, 660 * sc, w=64 * sc, gap=14 * sc, stroke=9 * sc, fill=col_b)
                if is_b3:
                    da.line([((RX0 + 520) * sc, 660 * sc), ((RX0 + 650) * sc, 660 * sc), ((RX0 + 650) * sc, 490 * sc)],
                            fill=rgba(VERM, 255), width=8 * sc)

                # Shared red `[ X ]` sink node
                tx, ty = (RX0 + 820) * sc, 490 * sc
                da.ellipse([tx - 86 * sc, ty - 86 * sc, tx + 86 * sc, ty + 86 * sc], fill=rgba(VERM, 255))
                draw_cross(da, tx, ty, r=36 * sc, stroke=13 * sc, fill=BONE)
            aa_shapes(im, _circuit)
            draw_cite(im, d, 'Bender, Gebru et al., "On the Dangers of Stochastic Parrots"  •  ACM FAccT, Mar 2021')

        elif beat_idx == 3:
            # Two wet-lab binding wells (`Adaptyv Bio`, `Twist Bioscience`) locking emerald curves + red loupe on pipette tip
            labs = ('Adaptyv Bio', 'Twist Bioscience')
            for idx, nm in enumerate(labs):
                x0 = RX0 + idx * 484
                d.rectangle([x0, 390, x0 + 444, 790], fill=rgba(JET, 255))
                draw_str(im, x0 + 28, 420, nm, 'mono_b', 20, fill=STONE_DARK)
                # Sigmoidal binding affinity curve (`Kd`)
                def _curve(da, sc, bx=x0):
                    pts = []
                    for step in range(25):
                        u = step / 24.0
                        px = bx + 36 + u * 372
                        sig = 1.0 / (1.0 + math.exp(-10.0 * (u - 0.45)))
                        py = 730 - sig * 230
                        pts.append((px * sc, py * sc))
                    da.line(pts, fill=rgba(EMER, 255), width=9 * sc)
                aa_shapes(im, _curve)
                draw_str(im, x0 + 36, 474, 'Kd < 2 nM', 'mono_b', 22, fill=EMER)

            # Vector pipette tip above right well, circled by a red spotlight ring
            if t >= ts[3] + 0.24:
                ul = back(seg(t, ts[3] + 0.24, ts[3] + 0.52), 1.35)
                def _pipette(da, sc):
                    px, py = (RX0 + 706) * sc, 250 * sc
                    da.rectangle([px - 16 * sc, py - 95 * sc, px + 16 * sc, py - 15 * sc], fill=rgba(JET, 255))
                    da.polygon([(px - 14 * sc, py - 15 * sc), (px + 14 * sc, py - 15 * sc), (px + 4 * sc, py + 72 * sc), (px - 4 * sc, py + 72 * sc)],
                               fill=rgba(JET, 255))
                    da.ellipse([px - 7 * sc, py + 82 * sc, px + 7 * sc, py + 98 * sc], fill=rgba(EMER, 255))
                    rad = int(112 * ul) * sc
                    if rad > 12:
                        da.ellipse([px - rad, py - rad, px + rad, py + rad], outline=rgba(VERM, 255), width=9 * sc)
                aa_shapes(im, _pipette)
            draw_cite(im, d, 'Anthropic Autonomous Protein Binders (Adaptyv Bio & Twist Bioscience)  •  Aug & Oct 2026  •  anthropic.com')

        elif beat_idx == 4:
            # Clean 2-bar empirical comparison: `0` (prior) vs `14 / 15` (2026 de novo binders)
            d.line([(RX0 + 40, 740), (RX1 - 40, 740)], fill=rgba(JET, 255), width=4)
            draw_str(im, RX0 + 220, 620, '0', 'disp', 104, fill=STONE, anchor='tc')
            draw_str(im, RX0 + 220, 766, 'Pre-2026', 'mono_b', 20, fill=STONE, anchor='tc')

            u = eo(seg(t, ts[4] - 0.08, ts[4] + 0.34), 3)
            bh = int(490 * u)
            d.rectangle([RX0 + 500, 740 - bh, RX0 + 840, 740], fill=rgba(EMER, 255))
            if u > 0.55:
                draw_str(im, RX0 + 670, 740 - bh + 56, '14/15', 'disp', 112, fill=BONE, anchor='tc')
            draw_str(im, RX0 + 670, 766, '2026 Targets Bound', 'mono_b', 20, fill=JET, anchor='tc')
            draw_cite(im, d, 'Anthropic Multi-Target & Scorpion-Neurotoxin Binder Study  •  Oct 2026  •  anthropic.com')

        else:
            # Beats 6 & 7: Two-position rotary/toggle switch: `[ Human + AI ] -> ?` flips to `[ AI ] -> !`
            is_b7 = (beat_idx >= 6)
            # Top position: Human silhouette + AI square -> `?`
            al_top = 100 if is_b7 else 255
            d.rectangle([RX0 + 40, 215, RX0 + 560, 435], fill=rgba(EMER, al_top))
            draw_str(im, RX0 + 300, 286, 'HUMAN + AI', 'disp', 64, fill=BONE, alpha=al_top, anchor='tc')
            d.rectangle([RX0 + 630, 215, RX1 - 40, 435], outline=rgba(VERM, al_top), width=6)
            draw_str(im, (RX0 + 630 + RX1 - 40) // 2, 260, '?', 'disp', 112, fill=VERM, alpha=al_top, anchor='tc')

            if is_b7:
                u7 = back(seg(t, ts[6] - 0.08, ts[6] + 0.24), 1.35)
                d.rectangle([RX0 + 40, 525, RX0 + 560, 755], fill=rgba(JET, 255))
                draw_str(im, RX0 + 300, 598, 'AI SOLO', 'disp', 68, fill=BONE, anchor='tc')
                w_al = int((RX1 - 40 - (RX0 + 630)) * cl(u7))
                if w_al > 8:
                    d.rectangle([RX0 + 630, 525, RX0 + 630 + w_al, 755], fill=rgba(VERM, 255))
                if u7 > 0.60:
                    draw_str(im, (RX0 + 630 + RX1 - 40) // 2, 570, '!', 'disp', 124, fill=BONE, anchor='tc')
                draw_cite(im, d, 'Lu et al., "The AI Scientist"  •  Sakana AI / Oxford, Aug 2024  •  arxiv.org/abs/2408.06292')
            else:
                draw_cite(im, d, 'Gottweis et al., "Towards an AI Co-Scientist"  •  Google Research, Feb 2025  •  arxiv.org/abs/2502.18864')


# ==============================================================================
# S06: The Ledger — `$33B`, Nasdaq IPO Loupe, Exact Dated Quotes, & Flag Plant
# ==============================================================================

class S06(DiptychScene):
    name = 's06'

    def build(s):
        c1 = s.cap('c1', 'AI is just a tool.', dur=3.45)
        s.hold('ch6_gap', 0.25)
        c2 = s.cap('c2', 'And if people use the tool, nobody will pay.', lead=0.18)
        c3 = s.cap('c3', 'And if they pay, they’re experimenting.', lead=0.18)
        c4 = s.cap('c4', 'And if they renew, they’re still experimenting.', lead=0.18)
        c5 = s.cap('c5', 'And if it’s thirty-three billion dollars, revenue isn’t profit.', lead=0.20)
        c6 = s.cap('c6', 'And if it’s the biggest IPO in history, the stock fell the day it proved Riemann.', lead=0.24)
        s.breath('b6', 1.45)
        c7 = s.cap('c7', 'And if it turns a profit, it’s taking jobs it can’t do.', lead=0.20)
        c8 = s.cap('c8', 'And if people benefit, I never said otherwise.', lead=0.20)
        c9 = s.cap('c9', 'And if you find where I said otherwise, that was before the improvements.', lead=0.24)
        c10 = s.cap('c10', 'And if the improvements are what I said could never happen,', lead=0.22)
        c11 = s.cap('c11', 'I was only pushing the industry to do better.', lead=0.28)
        s.hold('end', 0.95)

        s.ts = [c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11]
        s.cue['music_stop'] = c11 - 0.14

        s.act('open', c1 + 0.08, 0.22, (960, 540), 'stamp', vol=0.92)
        s.act('pay0', c2 + 0.06, 0.22, (1388, 520), 'clack', vol=0.86)
        s.act('exp1', c3 - 0.08, 0.22, (1240, 480), 'tick', vol=0.88)
        s.act('exp2', c4 - 0.08, 0.22, (1620, 480), 'clack', vol=0.92)
        s.act('arr33', c5 - 0.10, 0.24, (1240, 480), 'stamp', vol=0.94)
        s.act('ipo', c6 - 0.10, 0.24, (1388, 480), 'slide', dur=0.50, vol=0.86)
        s.act('loupe', c6 + 0.48, 0.22, (1610, 340), 'tick', vol=0.94)
        s.act('jobs', c7 - 0.08, 0.22, (1388, 480), 'slap', vol=0.90)
        s.act('never', c8 - 0.08, 0.24, (1388, 480), 'slide', dur=0.38, vol=0.90)
        s.act('quotes', c9 - 0.06, 0.24, (1388, 460), 'clack', vol=0.90)
        s.snd(c9 + 0.85, 'slap', vol=0.88)

        s.act('pillars', c10 - 0.10, 0.24, (1388, 520), 'tick', vol=0.84)
        for k in range(1, 6):
            s.snd(c10 - 0.10 + k * 0.09, 'tick', vol=0.76 if k < 3 else 0.28)

        # Solo dry click in pure room silence on `"I was only pushing the industry to do better."`
        s.act('flag', c11 + 0.06, 0.24, (1760, 210), 'tick', vol=0.92)

    def paint_visual(s, im, d, t, beat_idx):
        ts = s.ts

        if beat_idx == 1:
            # Steep emerald `100M` user curve vs flat red `$0` baseline
            d.line([(RX0 + 40, 740), (RX1 - 40, 740)], fill=rgba(RULE_LIGHT, 255), width=3)
            def _users(da, sc):
                pts = [((RX0 + 40 + k * 52) * sc, int(720 - 460 * ((k / 16.0) ** 2.1)) * sc) for k in range(17)]
                da.line(pts, fill=rgba(EMER, 255), width=10 * sc)
                da.line([((RX0 + 40) * sc, 740 * sc), ((RX1 - 40) * sc, 740 * sc)], fill=rgba(VERM, 255), width=10 * sc)
            aa_shapes(im, _users)
            draw_str(im, RX0 + 52, 224, '100M users', 'disp', 64, fill=EMER)
            draw_str(im, RX1 - 60, 616, '$0', 'disp', 84, fill=VERM, anchor='tr')
            draw_cite(im, d, 'UBS Global Wealth Management Study (100M Active Users)  •  Reuters, Feb 2023  •  reuters.com')

        elif beat_idx in (2, 3):
            # 3-year renewal timeline (`Yr 1: $20/mo` -> `Yr 3`) with a red lab-flask tag sliding right
            is_b4 = (beat_idx == 3)
            cols = [('2023', '$20/mo', True), ('2024', '$20/mo', is_b4), ('2025-26', 'Enterprise', is_b4)]
            for k, (yr, sub, lit) in enumerate(cols):
                x0 = RX0 + 20 + k * 310
                d.rectangle([x0, 350, x0 + 280, 650], fill=rgba(EMER if lit else BONE_DIM, 255))
                draw_str(im, x0 + 140, 415, yr, 'disp', 68, fill=BONE if lit else STONE, anchor='tc')
                draw_str(im, x0 + 140, 520, sub, 'mono_b', 22, fill=BONE if lit else STONE, anchor='tc')

            u_sl = eio(seg(t, ts[3] - 0.06, ts[3] + 0.34)) if is_b4 else 0.0
            fx = int(lerp(RX0 + 160, RX0 + 780, u_sl))
            # Red Erlenmeyer flask icon sliding along the top to tag Year 1 -> Year 3 as an "experiment"
            def _flask(da, sc):
                cx, cy = fx * sc, 255 * sc
                da.ellipse([cx - 58 * sc, cy - 58 * sc, cx + 58 * sc, cy + 58 * sc], fill=rgba(VERM, 255))
                da.rectangle([cx - 10 * sc, cy - 34 * sc, cx + 10 * sc, cy - 10 * sc], fill=rgba(BONE, 255))
                da.polygon([(cx - 10 * sc, cy - 10 * sc), (cx + 10 * sc, cy - 10 * sc), (cx + 28 * sc, cy + 28 * sc), (cx - 28 * sc, cy + 28 * sc)],
                           fill=rgba(BONE, 255))
            aa_shapes(im, _flask)
            draw_cite(im, d, 'OpenAI ChatGPT Plus (Feb 2023) & Menlo Ventures Enterprise AI Reports (2024-2026)  •  menlovc.com')

        elif beat_idx == 4:
            # Towering `$33B` emerald bar beside `Gross != Net`
            u = eo(seg(t, ts[4] - 0.08, ts[4] + 0.30), 3)
            bh = int(540 * u)
            d.rectangle([RX0 + 30, 780 - bh, RX0 + 440, 780], fill=rgba(EMER, 255))
            if u > 0.55:
                draw_str(im, RX0 + 235, 780 - bh + 60, '$33B', 'disp', 132, fill=BONE, anchor='tc')
            aa_shapes(im, lambda da, sc: draw_neq(da, (RX0 + 560) * sc, 540 * sc, w=72 * sc, gap=16 * sc, stroke=12 * sc, fill=VERM))
            d.rectangle([RX0 + 660, 480, RX1 - 30, 600], outline=rgba(VERM, 255), width=6)
            draw_str(im, (RX0 + 660 + RX1 - 30) // 2, 504, 'NET', 'disp', 60, fill=VERM, anchor='tc')
            draw_cite(im, d, 'Anthropic Pre-IPO S-1 Financial Disclosures (>$33B ARR)  •  Nov 2026  •  sec.gov')

        elif beat_idx == 5:
            # Historic Nasdaq IPO ascending curve (`$83/sh`, `$1.5T`) + circular red loupe on the tiny Nov 20 Riemann dip
            u_w = eo(seg(t, ts[5] - 0.10, ts[5] + 0.44), 3)
            draw_str(im, RX0, 150, 'Anthropic Nasdaq IPO  •  $1.5T', 'mono_b', 22, fill=JET)
            def _ipo(da, sc):
                max_x = int(lerp(RX0 + 60, RX1, u_w))
                pts = [
                    (RX0, 780), (RX0 + 240, 680), (RX0 + 480, 520), (RX0 + 660, 330),
                    (RX0 + 700, 368),   # Nov 20 Riemann-day dip
                    (RX0 + 750, 290), (RX1, 210),
                ]
                clipped = [(px * sc, py * sc) for px, py in pts if px <= max_x]
                if len(clipped) >= 2:
                    poly = [(RX0 * sc, 780 * sc)] + clipped + [(clipped[-1][0], 780 * sc)]
                    da.polygon(poly, fill=rgba(EMER, 255))
                if t >= ts[5] + 0.46:
                    ul = back(seg(t, ts[5] + 0.46, ts[5] + 0.74), 1.4)
                    rad = int(124 * ul) * sc
                    cx, cy = (RX0 + 700) * sc, 352 * sc
                    if rad > 12:
                        da.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                                   fill=rgba(JET, 255), outline=rgba(VERM, 255), width=11 * sc)
                        da.line([(cx - 82 * sc, cy - 32 * sc), (cx - 10 * sc, cy - 14 * sc),
                                 (cx + 12 * sc, cy + 46 * sc), (cx + 82 * sc, cy - 36 * sc)],
                                fill=rgba(VERM, 255), width=9 * sc)
            aa_shapes(im, _ipo)
            if t >= ts[5] + 0.58:
                draw_str(im, RX0 + 700, 500, '-1.8%  (Nov 20)', 'mono_b', 20, fill=VERM, anchor='tc')
            draw_cite(im, d, 'Anthropic Nasdaq IPO (Nov 19, 2026) & Riemann Proof Trading (Nov 20, 2026)  •  cnn.com')

        elif beat_idx == 6:
            # Positive GAAP profit bar (`+$ Net Profit`) alongside the self-contradicting job bars (`0% Capable` vs `100% Replaced`)
            d.line([(RX0 + 24, 736), (RX1 - 24, 736)], fill=rgba(JET, 255), width=4)
            d.rectangle([RX0 + 36, 266, RX0 + 316, 736], fill=rgba(EMER, 255))
            draw_str(im, RX0 + 176, 412, '+$', 'disp', 124, fill=BONE, anchor='tc')
            draw_str(im, RX0 + 176, 760, 'Net Profit', 'mono_b', 20, fill=JET, anchor='tc')

            # Middle slot: `0%` capability claim
            draw_str(im, RX0 + 482, 622, '0%', 'disp', 92, fill=STONE, anchor='tc')
            draw_str(im, RX0 + 482, 760, 'Can Do Job', 'mono_b', 20, fill=STONE, anchor='tc')

            # Right slot: `100%` job-displacement claim shooting up simultaneously
            u_j = eo(seg(t, ts[6] + 0.08, ts[6] + 0.42), 3)
            jh = int(470 * u_j)
            d.rectangle([RX0 + 644, 736 - jh, RX1 - 36, 736], fill=rgba(VERM, 255))
            if u_j > 0.55:
                draw_str(im, (RX0 + 644 + RX1 - 36) // 2, 736 - jh + 44, '100%', 'disp', 92, fill=BONE, anchor='tc')
            draw_str(im, (RX0 + 644 + RX1 - 36) // 2, 760, 'Jobs Taken', 'mono_b', 20, fill=VERM, anchor='tc')
            draw_cite(im, d, 'Goldman Sachs Global Investment Research, Generative AI & Labor Reports  •  goldmansachs.com')

        elif beat_idx == 7:
            # Post History Purge: 4 dated `@skeptic` posts (`2021..2024`) hold briefly, then delete 1-by-1 -> `0 posts found`!
            post_dates = ('Mar 2021', 'Mar 2022', 'Sep 2023', 'Oct 2024')
            del_times = [ts[7] + 0.48 + k * 0.26 for k in range(4)]
            remaining = sum(1 for dt in del_times if t < dt)

            # Top dark archive search bar
            d.rectangle([RX0, 168, RX1, 240], fill=rgba(JET, 255))
            draw_str(im, RX0 + 28, 191, 'Post History  •  query: "AI will never"', 'mono_b', 19, fill=BONE)
            cnt_txt = f'{remaining} posts' if remaining > 0 else '0 posts found'
            draw_str(im, RX1 - 28, 191, cnt_txt, 'mono_b', 19, fill=VERM if remaining == 0 else EMER, anchor='tr')

            for idx, dt_lbl in enumerate(post_dates):
                yy = 272 + idx * 144
                is_del = (t >= del_times[idx])
                if not is_del:
                    d.rectangle([RX0, yy, RX1, yy + 120], fill=rgba(BONE, 255), outline=rgba(JET, 255), width=3)
                    draw_str(im, RX0 + 26, yy + 18, f'@skeptic  •  {dt_lbl}', 'mono_b', 17, fill=JET)
                    d.rectangle([RX0 + 26, yy + 58, RX1 - 160 + (idx % 2) * 70, yy + 72], fill=rgba(JET, 210))
                    d.rectangle([RX0 + 26, yy + 84, RX0 + 480 + (idx % 3) * 80, yy + 98], fill=rgba(STONE, 180))
                else:
                    d.rectangle([RX0, yy, RX1, yy + 120], fill=rgba(BONE_DIM, 180), outline=rgba(RULE_LIGHT, 255), width=2)
                    draw_str(im, RX0 + 26, yy + 18, dt_lbl, 'mono', 16, fill=STONE)
                    draw_str(im, RCX, yy + 48, '[ Post deleted ]', 'mono_b', 22, fill=VERM, anchor='tc')

        elif beat_idx == 8:
            # Beat 9 (~4:05): Two authentic verbatim dated quote cards stacked cleanly in the right pane,
            # struck cleanly through the exact optical x-height midpoint (`strikethrough_y`)!
            # Card 1: Gary Marcus (Nautilus, March 10, 2022)
            c1_y = 175
            d.rectangle([RX0, c1_y, RX1, c1_y + 276], fill=rgba(BONE, 255), outline=rgba(JET, 255), width=3)
            d.rectangle([RX0, c1_y, RX1, c1_y + 48], fill=rgba(JET, 255))
            draw_str(im, RX0 + 24, c1_y + 13, 'Gary Marcus  •  Nautilus  •  March 10, 2022', 'mono_b', 18, fill=BONE)
            q1_y = c1_y + 98
            w_q1 = draw_str(im, RX0 + 32, q1_y, '“Deep learning is hitting a wall.”', 'serif_b', 42, fill=JET)
            draw_str(im, RX0 + 32, c1_y + 224, 'nautil.us/deep-learning-is-hitting-a-wall-238440', 'mono', 16, fill=STONE)

            # Card 2: Yann LeCun (@ylecun on X, September 13, 2023)
            c2_y = 495
            d.rectangle([RX0, c2_y, RX1, c2_y + 320], fill=rgba(BONE, 255), outline=rgba(JET, 255), width=3)
            d.rectangle([RX0, c2_y, RX1, c2_y + 48], fill=rgba(JET, 255))
            draw_str(im, RX0 + 24, c2_y + 13, 'Yann LeCun  •  @ylecun on X  •  September 13, 2023', 'mono_b', 18, fill=BONE)
            q2a_y = c2_y + 88
            q2b_y = c2_y + 144
            w_q2a = draw_str(im, RX0 + 32, q2a_y, '“Auto-Regressive LLMs can’t plan', 'serif_b', 38, fill=JET)
            w_q2b = draw_str(im, RX0 + 32, q2b_y, '(and can’t really reason).”', 'serif_b', 38, fill=JET)
            draw_str(im, RX0 + 32, c2_y + 268, 'x.com/ylecun  •  13 Sep 2023', 'mono', 16, fill=STONE)

            # Exact optical x-height strikethroughs (`strike_rect`, 4 px crisp line)
            u_s1 = eo(seg(t, ts[8] + 0.85, ts[8] + 1.15), 3)
            u_s2 = eo(seg(t, ts[8] + 1.02, ts[8] + 1.34), 3)
            strike_rect(d, RX0 + 32, q1_y, w_q1, 'serif_b', 42, progress=u_s1, thickness=4, pad_x=4, fill=VERM)
            strike_rect(d, RX0 + 32, q2a_y, w_q2a, 'serif_b', 38, progress=u_s2, thickness=4, pad_x=4, fill=VERM)
            strike_rect(d, RX0 + 32, q2b_y, w_q2b, 'serif_b', 38, progress=u_s2, thickness=4, pad_x=4, fill=VERM)

            draw_cite(im, d, 'Gary Marcus, Nautilus (Mar 10, 2022)  •  Yann LeCun, @ylecun on X (Sep 13, 2023)')

        else:
            # Beats 10 & 11: 6 ascending Emerald milestone columns; on Beat 11 (silence!), a small red flag plants on top!
            cols = [
                ('17M', 0.62),
                ('97%', 0.70),
                ('110m', 0.78),
                ('500K', 0.85),
                ('14/15', 0.92),
                ('$33B', 1.00),
            ]
            for k, (val, h_frac) in enumerate(cols):
                px0 = RX0 + k * 160
                d.rectangle([px0, 260, px0 + 140, 820], outline=rgba(RULE_LIGHT, 255), width=2)
                tk = ts[9] - 0.10 + k * 0.09
                if t >= tk:
                    uk = eo(seg(t, tk, tk + 0.26), 3) if beat_idx == 9 else 1.0
                    ph = int(560 * h_frac * uk)
                    d.rectangle([px0, 820 - ph, px0 + 140, 820], fill=rgba(EMER, 255))
                    if uk > 0.75:
                        draw_str(im, px0 + 70, 820 - ph + 28, val, 'disp', 44, fill=BONE, anchor='tc')

            if beat_idx >= 10:
                # Wordless comic turn in dead silence: tiny red pennant flag plants atop the tallest (`$33B`) emerald pillar!
                uf = back(seg(t, ts[10] + 0.04, ts[10] + 0.34), 1.5)
                fx = RX0 + 5 * 160 + 70
                pole_h = int(124 * uf)
                if pole_h > 6:
                    d.line([(fx, 260), (fx, 260 - pole_h)], fill=rgba(JET, 255), width=6)
                if uf > 0.45:
                    d.polygon([(fx + 3, 260 - pole_h), (fx + 88, 260 - pole_h + 26), (fx + 3, 260 - pole_h + 52)],
                              fill=rgba(VERM, 255))


# ==============================================================================
# S07: Coda — Pure Black Void (`1.65s` Silence) & Understated Credits
# ==============================================================================

class S07(Scene):
    name = 's07'
    bg = JET
    diegetic_text = True
    fin = 0.0
    fout = 1.25

    def pre(s):
        s.actions = []

    def act(s, kind, t0, span=0.22, xy=(960, 520), snd_name=None, **kw):
        s.actions.append(dict(kind=kind, t0=float(t0), t1=float(t0 + span), xy=xy, fg=bool(snd_name)))
        if snd_name:
            s.snd(t0, snd_name, **kw)

    def build(s):
        s.hold('gutter', 1.65)
        c1 = s.cap('c1', 'So really,', dur=2.25)
        c2 = s.cap('c2', 'you’re welcome.', dur=3.15, lead=0.12)
        s.hold('after_joke', 1.75)

        s.t_credits = s.hold('credits', 6.00)
        s.cue['lamp_off'] = s.t_credits
        s.hold('tail', 1.25)

        s.c1, s.c2 = c1, c2
        s.act('so_really', c1 + 0.08, 0.22, (960, 440), 'tick', vol=0.46)
        s.act('welcome', c2 + 0.10, 0.24, (960, 560), 'lamp', vol=0.64)

    def frame(s, t):
        im = Image.new('RGBA', (W, H), rgba(JET, 255))
        d = ImageDraw.Draw(im, 'RGBA')

        if t < s.t_credits:
            fade_out = 1.0 - ss(seg(t, s.t_credits - 0.50, s.t_credits))
            if t >= s.c1:
                al1 = int(255 * seg(t, s.c1, s.c1 + 0.35) * fade_out)
                draw_str(im, 960, 404, 'So really,', 'serif', 78, fill=BONE, alpha=al1, anchor='tc')
            if t >= s.c2:
                al2 = int(255 * seg(t, s.c2, s.c2 + 0.35) * fade_out)
                draw_str(im, 960, 518, 'you’re welcome.', 'serif_bi', 108, fill=VERM, alpha=al2, anchor='tc')
        else:
            al = int(255 * ss(seg(t, s.t_credits + 0.30, s.t_credits + 1.20)))
            draw_str(im, 960, 396, 'The AI Skeptic’s Prayer', 'serif_b', 88, fill=BONE, alpha=al, anchor='tc')
            draw_str(im, 960, 536, 'Dave Goldblatt', 'serif', 38, fill=STONE_DARK, alpha=al, anchor='tc')
            draw_str(im, 960, 600, 'davesquickhits.substack.com', 'mono', 22, fill=EMER, alpha=al, anchor='tc')

        fr = np.asarray(im.convert('RGB'), dtype=np.uint8).copy()
        if s.fout and t > s.dur - s.fout:
            g = 1.0 - ss(seg(t, s.dur - s.fout, s.dur))
            fr = np.clip(fr.astype(np.float32) * g, 0, 255).astype(np.uint8)
        return fr
