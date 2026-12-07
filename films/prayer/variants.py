"""Ten escalating-variance audition cuts (`./film prayer variants`) for "The AI Skeptic's Prayer".

Built 100% directly on `engine.Scene` with ZERO `Aeon` tabletop props, walnut wood, lamp vignette,
rubber stamps, yellow Post-its, or floating Sharpies. Each variant (`V01`..`V10`) invents a distinct
visual system derived from THIS essay's own liturgical form and concrete domain nouns:

  V01 (1/10)  Liturgical Prayer Book     — rag-paper catechism where "And if..." verses indent rightward
  V02 (2/10)  FT/Economist Data Chart    — 97% bar surges across axis while the 50% target line flees past 100%
  V03 (3/10)  50/50 Split Scoreboard     — unchanging alabaster facts (left) vs spinning obsidian excuse flap (right)
  V04 (4/10)  Saul Bass Kinetic Poster   — full-bleed bone/black/vermilion poster blocks shoving prior claims aside
  V05 (5/10)  Dark-Mode CI & PR Blame    — Linux compiler build log [OK] auto-spawning inline PR review excuses
  V06 (6/10)  Braun Vernier Caliper      — gunmetal precision gauge whose threshold jaw ratchets away on a pawl click
  V07 (7/10)  Autonomous Dispatch Radar  — vector city radar zooming down to a 1-block sneak-walk footsteps trail
  V08 (8/10)  Pre-Wired State Machine    — double-bind flowchart routing 100% of branches to [DOESN'T COUNT] -> [YOU'RE WELCOME]
  V09 (9/10)  Financial IPO Terminal     — $33B + IPO curve with 8x loupe on a -1.8% Riemann blip & live quote rewrite
  V10 (10/10) Black-Void Silent Gutter   — pure theatre black, tiny margin telemetry, and a 1.6s silent hold before the turn
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from essayfilm.engine import *
from essayfilm import engine as _eng
from base import build_hungarian_cap_sprite, _draw_hungarian_word


def draw_str(im, x, y, txt, f_key='serif', size=40, fill=(20, 20, 24, 255), anchor='tl'):
    """Crisp single-line text helper with native Hungarian `ő` support and `tl`/`tc`/`tr`/`cc` anchoring."""
    f = font(f_key, size)
    w = f.getlength(txt.replace('ő', 'o').replace('Ő', 'O'))
    h = size * 1.18
    if anchor == 'tc':
        x -= w / 2.0
    elif anchor == 'tr':
        x -= w
    elif anchor == 'cc':
        x -= w / 2.0
        y -= h / 2.0
    elif anchor == 'cl':
        y -= h / 2.0
    rgba = fill if len(fill) == 4 else tuple(fill) + (255,)
    if 'ő' in txt or 'Ő' in txt:
        _draw_hungarian_word(im, x, y, txt, f, rgba)
    else:
        ImageDraw.Draw(im, 'RGBA').text((x, y), txt, font=f, fill=rgba)
    return w


def aa_layer(im, fn, scale=2):
    """2x supersampled antialiased vector overlay onto PIL `im`."""
    big = Image.new('RGBA', (W * scale, H * scale), (0, 0, 0, 0))
    fn(ImageDraw.Draw(big, 'RGBA'), scale)
    im.alpha_composite(big.resize((W, H), Image.Resampling.LANCZOS))


class WorldScene(Scene):
    """Clean `engine.Scene` base with custom subtitle styling (no `Aeon` wood, lamp cone, or HUD)."""
    bg = (245, 242, 234)
    diegetic_text = False
    cap_bg = None          # optional subtle pill or band color for non-diegetic worlds

    def pre(self):
        self.actions = []

    def cap(self, key, txt, dur=None, lead=0.0):
        if ('ő' in txt or 'Ő' in txt) and txt not in _eng._cap_cache:
            _eng._cap_cache[txt] = build_hungarian_cap_sprite(txt)
        return super().cap(key, txt, dur=dur, lead=lead)

    def act(self, kind, t0, span, xy=(960, 540), snd_name=None, **kw):
        self.actions.append(dict(kind=kind, t0=float(t0), t1=float(t0 + span), xy=xy, fg=bool(snd_name)))
        if snd_name:
            self.snd(t0, snd_name, **kw)

    def frame(self, t):
        im = Image.new('RGBA', (W, H), tuple(self.bg) + (255,))
        self.paint(im, ImageDraw.Draw(im, 'RGBA'), t)
        fr = np.asarray(im.convert('RGB'), dtype=np.uint8).copy()
        if not self.diegetic_text:
            self.draw_clean_captions(fr, t)
        return fr

    def draw_clean_captions(self, fr, t):
        for (a, b, txt) in self.caps:
            if a - 0.02 <= t <= b + 0.02:
                sp = cap_sprite(txt)
                op = min(seg(t, a, a + 0.20), 1.0 - seg(t, b - 0.18, b))
                rise = (1.0 - eo(seg(t, a, a + 0.28))) * 8.0
                y = H - 86 - sp.nlines * CAP_SIZE * 1.3 / 2 - 16 + rise
                if self.cap_bg is not None and op > 0.02:
                    # Subtle translucent backing pill on bright canvases so serif captions stay razor-sharp
                    pad_x, pad_y = int(sp.w / 2 + 34), int(sp.h / 2 + 10)
                    cy_box = int(y + sp.h / 2 - 14)
                    x0, x1 = max(0, W // 2 - pad_x), min(W, W // 2 + pad_x)
                    y0, y1 = max(0, cy_box - pad_y), min(H, cy_box + pad_y)
                    al = 0.88 * op
                    col = np.array(self.cap_bg, dtype=np.float32)
                    fr[y0:y1, x0:x1] = np.clip(fr[y0:y1, x0:x1] * (1.0 - al) + col * al, 0, 255).astype(np.uint8)
                place(fr, IDENT, sp, W / 2, y, op=op, shoff=(0, 2))

    def paint(self, im, d, t):
        pass


# ==============================================================================
# V01 (1/10): LITURGICAL PRAYER BOOK — Rag-cotton letterpress catechism
# ==============================================================================

class V01(WorldScene):
    name, slug, variance = 'v01', 'LITURGICAL BOOK', 1
    pitch = 'Sunlit letterpress prayer book where each "And if..." response indents further right across the page.'
    stealable = 'Diegetic prayer-book typography where every conditional retreat indents the margin rightward.'
    bg = (246, 240, 228)
    diegetic_text = True

    def build(s):
        c1 = s.cap('c1', 'AI can’t do math.')
        c2 = s.cap('c2', 'And if it proves Riemann, I’ll believe it when a machine verifies every line.', lead=0.35)
        c3 = s.cap('c3', 'And if Lean verifies every line, then Lean did the math.', lead=0.35)
        c4 = s.cap('c4', 'And if the proof is correct, correctness isn’t understanding.', lead=0.35)
        s.hold('end', 1.0)

        s.ts = [c1, c2, c3, c4]
        s.act('print', c1 + 0.05, 0.25, (380, 250), 'paper', vol=0.65)
        s.act('indent1', c2 + 0.05, 0.30, (520, 420), 'tick', vol=0.75)
        s.act('indent2', c3 + 0.05, 0.30, (680, 610), 'tick', vol=0.80)
        s.act('indent3', c4 + 0.05, 0.30, (840, 780), 'tick', vol=0.85)

    def paint(s, im, d, t):
        CRIM = (176, 38, 30, 255)
        INK_B = (24, 22, 20, 255)
        MUT = (128, 118, 104, 255)
        # Double letterpress rubric border
        d.rectangle([108, 74, W - 108, H - 74], outline=(204, 194, 176, 255), width=2)
        d.rectangle([118, 84, W - 118, H - 84], outline=(222, 214, 198, 255), width=1)
        draw_str(im, W / 2, 114, 'THE AI SKEPTIC’S PRAYER   •   FIRST LITANY', 'mono_b', 19, CRIM, anchor='tc')
        d.line([(168, 156), (W - 168, 156)], fill=(198, 188, 170, 255), width=2)

        # Stair-step crimson margin rule tracing the retreating goalpost down the page without crossing prior verses
        verses = [
            (s.ts[0], 200, 215, 'I.', ['AI can’t do math.'], 'serif_b', 50, INK_B, None),
            (s.ts[1], 455, 345, 'R1.', ['And if it proves Riemann,', 'I’ll believe it when a machine verifies every line.'],
             'serif', 40, INK_B, 'RECEIPT: 17M LINES'),
            (s.ts[2], 625, 520, 'R2.', ['And if Lean verifies every line,', 'then Lean did the math.'],
             'serif', 40, INK_B, 'LEAN 4: 0 SORRIES'),
            (s.ts[3], 795, 695, 'R3.', ['And if the proof is correct,', 'correctness isn’t understanding.'],
             'serif_i', 42, CRIM, 'CHECKED BY 3 KERNELS'),
        ]
        vis = [v for v in verses if t >= v[0]]
        for idx, v in enumerate(vis):
            t0, vx, vy = v[0], v[1], v[2]
            rx = vx - 82
            y_end = vis[idx + 1][2] - 14 if idx + 1 < len(vis) else (H - 135)
            d.line([(rx, vy - 6), (rx, y_end)], fill=(176, 38, 30, 130), width=2)
            if idx + 1 < len(vis):
                nx_r = vis[idx + 1][1] - 82
                d.line([(rx, y_end), (nx_r, y_end)], fill=(176, 38, 30, 130), width=2)

        for t0, vx, vy, rub, lines, f_k, sz, col, marginalia in verses:
            if t < t0:
                continue
            al = int(255 * eo(seg(t, t0, t0 + 0.30), 2))
            draw_str(im, vx - 64, vy + 6, rub, 'mono_b', 22, CRIM[:3] + (al,))
            for li, ln in enumerate(lines):
                draw_str(im, vx, vy + li * (sz * 1.24), ln, f_k, sz, col[:3] + (al,))
            if marginalia:
                d.rounded_rectangle([168, vy + 8, vx - 98, vy + 46], radius=4, fill=(234, 228, 214, al))
                draw_str(im, 180, vy + 16, marginalia, 'mono_b', 15, MUT[:3] + (al,))


# ==============================================================================
# V02 (2/10): FT / ECONOMIST BENCHMARK CHART — Runaway target line
# ==============================================================================

class V02(WorldScene):
    name, slug, variance = 'v02', 'BENCHMARK CHART', 2
    pitch = 'Clean FT/Economist chart where a 97% bar surges across the axis and scares the 50% bar past 100%.'
    stealable = 'Data-journalism chart whose crimson 50% finish line unpins and flees past 100% as the bar surges.'
    bg = (252, 244, 234)
    cap_bg = (24, 22, 20)

    def build(s):
        c1 = s.cap('c1', 'And if it fixes 2% of real bugs, call me at fifty.')
        c2 = s.cap('c2', 'And if it fixes 97%, the benchmark is saturated. Please stop doing this to benchmarks.', lead=0.45)
        s.hold('end', 1.0)
        s.t1, s.t2 = c1, c2
        s.act('pin50', c1 + 0.35, 0.25, (840, 440), 'tick', vol=0.9)
        s.act('surge97', c2 + 0.12, 0.42, (1380, 440), 'slide', dur=0.75, vol=0.85)
        s.act('flee', c2 + 0.58, 0.40, (1710, 440), 'tick', vol=1.0)

    def paint(s, im, d, t):
        TEAL = (13, 118, 128, 255)
        CRIM = (196, 32, 24, 255)
        INK_M = (22, 22, 24, 255)
        # Editorial top rule + FT-style header
        d.rectangle([120, 78, 220, 86], fill=INK_M)
        draw_str(im, 120, 104, 'Real-world software bugs resolved (%)', 'texs_b', 44, INK_M)
        draw_str(im, 120, 162, 'SWE-bench Verified  •  0% to 100% scale (plus emergency goalpost overflow zone)', 'mono', 20, (108, 102, 94))

        x0, x100 = 140, 1460
        y_top, y_bot = 250, 680
        # Overflow zone >100%
        flee_u = eo(seg(t, s.t2 + 0.45, s.t2 + 1.05), 3)
        if flee_u > 0.01:
            al = int(220 * flee_u)
            d.rectangle([x100, y_top, 1800, y_bot], fill=(242, 226, 218, al))
            draw_str(im, 1630, y_top + 16, 'OVERFLOW >100%', 'mono_b', 16, CRIM[:3] + (al,), anchor='tc')

        # Gridlines 0%, 25%, 50%, 75%, 100%
        for p in (0, 25, 50, 75, 100):
            gx = int(x0 + (x100 - x0) * (p / 100.0))
            d.line([(gx, y_top), (gx, y_bot)], fill=(212, 202, 188, 255), width=2 if p in (0, 100) else 1)
            draw_str(im, gx, y_bot + 16, f'{p}%', 'mono_b', 20, (92, 88, 82), anchor='tc')

        # Progress bar: 2.0% -> 97.0%
        surge_u = eio(seg(t, s.t2 + 0.10, s.t2 + 0.95))
        pct = lerp(2.0, 97.0, surge_u)
        bw = max(18, int((x100 - x0) * (pct / 100.0)))
        d.rounded_rectangle([x0, 395, x100, 535], radius=6, fill=(234, 226, 214, 255))
        d.rounded_rectangle([x0, 395, x0 + bw, 535], radius=6, fill=TEAL)
        draw_str(im, x0 + bw + 22, 424, f'{pct:04.1f}%', 'disp', 78, TEAL if pct > 50 else INK_M)

        # Diagonal "SATURATED" red stamp-free editorial banner when >90%
        if surge_u > 0.92:
            b_al = int(255 * seg(t, s.t2 + 1.05, s.t2 + 1.30))
            d.rounded_rectangle([420, 432, 960, 498], radius=4, fill=(196, 32, 24, b_al))
            draw_str(im, 690, 446, 'BENCHMARK SATURATED', 'mono_b', 28, (255, 250, 244, b_al), anchor='tc')

        # Movable crimson goalpost line: drops at 50% (x=800), then flees to 118% (x=1698)
        if t >= s.t1 + 0.25:
            pin_al = int(255 * seg(t, s.t1 + 0.25, s.t1 + 0.45))
            bar_x = int(lerp(x0 + 0.50 * (x100 - x0), 1698, flee_u))
            d.line([(bar_x, y_top - 18), (bar_x, y_bot + 8)], fill=CRIM[:3] + (pin_al,), width=5)
            lbl = 'CALL ME AT 50%' if flee_u < 0.35 else 'NEW BAR: REAL WORK'
            d.rounded_rectangle([bar_x - 118, y_top - 58, bar_x + 118, y_top - 16], radius=5, fill=CRIM[:3] + (pin_al,))
            draw_str(im, bar_x, y_top - 48, lbl, 'mono_b', 18, (255, 248, 242, pin_al), anchor='tc')


# ==============================================================================
# V03 (3/10): 50/50 SPLIT SCOREBOARD — Calm fact vs spinning excuse flap
# ==============================================================================

class V03(WorldScene):
    name, slug, variance = 'v03', 'SPLIT SCOREBOARD', 3
    pitch = '50/50 vertical split: immutable Firefox audit stats on alabaster left vs cycling obsidian excuse board on right.'
    stealable = '50/50 light-vs-dark split isolating one steady empirical fact from a rapidly cycling excuse counter.'
    bg = (240, 243, 247)
    diegetic_text = True

    def build(s):
        c1 = s.cap('c1', 'AI can’t write software.')
        c2 = s.cap('c2', 'And if it finds 271 holes in Firefox, an expert could have found them.', lead=0.35)
        c3 = s.cap('c3', 'And if experts hadn’t, they were busy.', lead=0.35)
        c4 = s.cap('c4', 'And if it finds a bug that hid for twenty-seven years, what’s the rush?', lead=0.35)
        s.hold('end', 1.0)
        s.ts = [c1, c2, c3, c4]
        for idx, tc in enumerate(s.ts):
            s.act(f'flap{idx}', tc + 0.08, 0.24, (1440, 480), 'clack' if idx == 3 else 'tick', vol=0.95)

    def paint(s, im, d, t):
        # Right half deep matte obsidian
        d.rectangle([960, 0, W, H], fill=(15, 17, 22, 255))
        d.line([(960, 0), (960, H)], fill=(58, 64, 76, 255), width=2)

        # LEFT HALF: Rock-steady, unchanging empirical record
        draw_str(im, 96, 110, 'EMPIRICAL RECORD  •  UNCHANGED', 'mono_b', 20, (86, 96, 110))
        d.rounded_rectangle([96, 165, 864, 590], radius=14, fill=(255, 255, 255, 255), outline=(210, 216, 224, 255), width=2)
        draw_str(im, 136, 200, 'MOZILLA FIREFOX SECURITY AUDIT', 'mono_b', 20, (16, 128, 92))
        draw_str(im, 136, 240, '271', 'disp', 184, (18, 22, 28))
        draw_str(im, 438, 292, 'CONFIRMED', 'texs_b', 38, (18, 22, 28))
        draw_str(im, 438, 340, 'VULNERABILITIES', 'texs_b', 38, (18, 22, 28))
        d.line([(136, 468), (824, 468)], fill=(224, 228, 234, 255), width=2)
        draw_str(im, 136, 494, 'OLDEST BUG PATCHED:  1999 -> 2026  (27 YEARS)', 'mono_b', 19, (64, 72, 84))
        draw_str(im, 136, 534, 'PRIOR HUMAN FINDS:   0', 'mono', 19, (110, 118, 130))

        # RIGHT HALF: Cycling excuse stack with live counter
        entries = [
            (s.ts[0], '14', ['AI can’t write software.']),
            (s.ts[1], '15', ['And if it finds 271 holes in Firefox,', 'an expert could have found them.']),
            (s.ts[2], '16', ['And if experts hadn’t,', 'they were busy.']),
            (s.ts[3], '17', ['And if it finds a bug that hid for', 'twenty-seven years, what’s the rush?']),
        ]
        active_idx = 0
        for i, (tc, _, _) in enumerate(entries):
            if t >= tc:
                active_idx = i
        cur_num = entries[active_idx][1]
        draw_str(im, 1040, 110, 'ACTIVE SKEPTIC STANDARD', 'mono_b', 20, (148, 156, 170))
        d.rounded_rectangle([1680, 98, 1830, 146], radius=6, fill=(224, 62, 45, 255))
        draw_str(im, 1755, 111, f'SHIFT #{cur_num}', 'mono_b', 19, (255, 248, 244), anchor='tc')

        y_cursor = 195
        for i, (tc, num, lines) in enumerate(entries):
            if t < tc:
                continue
            is_cur = (i == active_idx)
            box_h = 108 if len(lines) == 1 else 142
            bg_c = (30, 35, 45, 255) if is_cur else (21, 24, 31, 255)
            out_c = (224, 62, 45, 255) if is_cur else (44, 50, 62, 255)
            d.rounded_rectangle([1040, y_cursor, 1830, y_cursor + box_h], radius=10, fill=bg_c, outline=out_c, width=2)
            txt_c = (246, 243, 236, 255) if is_cur else (106, 114, 128, 255)
            for li, ln in enumerate(lines):
                ly = y_cursor + 26 + li * 46
                w_ln = draw_str(im, 1072, ly, ln, 'serif_b' if is_cur else 'serif', 35, txt_c)
                if not is_cur:
                    d.line([(1070, ly + 22), (1074 + int(w_ln), ly + 22)], fill=(224, 62, 45, 190), width=3)
            y_cursor += box_h + 22


# ==============================================================================
# V04 (4/10): SAUL BASS KINETIC POSTER — Full-bleed color-block collisions
# ==============================================================================

class V04(WorldScene):
    name, slug, variance = 'v04', 'KINETIC POSTER', 4
    pitch = 'Full-bleed Saul Bass geometric poster blocks in bone, jet black, and vermilion with zero subtitle strip.'
    stealable = 'Full-screen kinetic poster typography that physically shoves old claims off screen and inverts on the turn.'
    bg = (244, 241, 232)
    diegetic_text = True

    def build(s):
        c1 = s.cap('c1', 'AI can’t make video.')
        c2 = s.cap('c2', 'And if they talk, it’s only eight seconds.', lead=0.25)
        c3 = s.cap('c3', 'And if it runs 110 minutes, it won’t be good.', lead=0.25)
        c4 = s.cap('c4', 'And if you know how it was made and still like it, your taste is the problem.', lead=0.30)
        s.hold('end', 1.0)
        s.ts = [c1, c2, c3, c4]
        s.act('b1', c1 + 0.05, 0.25, (960, 540), 'slap', vol=0.85)
        s.act('b2', c2 + 0.05, 0.30, (960, 620), 'tick', vol=0.90)
        s.act('b3', c3 + 0.05, 0.35, (960, 540), 'slide', dur=0.35, vol=0.90)
        s.act('b4', c4 + 0.05, 0.30, (960, 540), 'clack', vol=1.20)

    def paint(s, im, d, t):
        BONE = (244, 241, 232, 255)
        JET = (14, 14, 16, 255)
        VERM = (222, 58, 36, 255)
        TEAL = (18, 128, 106, 255)

        if t < s.ts[2]:
            # Stage 1 & 2: Bone poster split horizontally by black 8-second bar
            u2 = eo(seg(t, s.ts[1], s.ts[1] + 0.36), 3) if t >= s.ts[1] else 0.0
            y_shift = int(-150 * u2)
            draw_str(im, 120, 380 + y_shift, 'AI CAN’T MAKE VIDEO.', 'disp', 142, JET)
            if u2 > 0.01:
                bh = int(380 * u2)
                d.rectangle([0, H - bh, W, H], fill=JET)
                draw_str(im, 120, H - bh + 56, 'AND IF THEY TALK:', 'mono_b', 26, VERM)
                draw_str(im, 120, H - bh + 104, 'IT’S ONLY 8 SECONDS.', 'disp', 132, BONE)
        elif t < s.ts[3]:
            # Stage 3: 110 MINUTES block shoves sideways from left across the frame
            u3 = eo(seg(t, s.ts[2], s.ts[2] + 0.42), 3)
            w3 = int(W * u3)
            d.rectangle([0, 0, W, H], fill=JET)
            draw_str(im, 120 + w3, 420, 'IT’S ONLY 8 SECONDS.', 'disp', 132, BONE)
            d.rectangle([0, 0, w3, H], fill=BONE)
            if w3 > 180:
                draw_str(im, w3 - W + 120, 180, 'FEATURE RUNTIME: 110 MINUTES', 'mono_b', 28, TEAL)
                draw_str(im, w3 - W + 120, 250, '110 MIN.', 'disp', 220, JET)
                draw_str(im, w3 - W + 120, 540, 'AND IF IT RUNS 110 MINUTES,', 'texs_b', 52, JET)
                draw_str(im, w3 - W + 120, 616, 'IT WON’T BE GOOD.', 'disp', 118, VERM)
        else:
            # Stage 4: Full-screen vermilion inversion on the ad hominem turn
            u4 = eo(seg(t, s.ts[3], s.ts[3] + 0.34), 3)
            h4 = int(H * u4)
            d.rectangle([0, 0, W, h4], fill=VERM)
            if h4 > 220:
                draw_str(im, 120, 190, 'AND IF YOU KNOW HOW IT WAS MADE AND STILL LIKE IT:', 'mono_b', 28, JET)
                draw_str(im, 120, 275, 'YOUR TASTE', 'disp', 196, BONE)
                draw_str(im, 120, 495, 'IS THE PROBLEM.', 'disp', 196, JET)


# ==============================================================================
# V05 (5/10): DARK-MODE CI & PR BLAME — Live Linux compiler log vs @skeptic
# ==============================================================================

class V05(WorldScene):
    name, slug, variance = 'v05', 'TERMINAL & PR BLAME', 5
    pitch = 'GitHub-dark CI terminal booting Linux from 16 agents while @skeptic auto-posts inline PR excuses.'
    stealable = 'Split IDE pane where every green [PASS] line auto-triggers a dismissive PR review comment 150ms later.'
    bg = (13, 17, 23)

    def build(s):
        c1 = s.cap('c1', 'And if sixteen of them build a compiler that boots Linux, I read the limitations.')
        c2 = s.cap('c2', 'And if it finds a bug that hid for twenty-seven years, what’s the rush?', lead=0.45)
        s.hold('end', 1.0)
        s.t1, s.t2 = c1, c2
        s.act('ci1', c1 + 0.15, 0.25, (520, 340), 'tick', vol=0.75)
        s.act('pr1', c1 + 0.95, 0.30, (1420, 340), 'slap', vol=0.80)
        s.act('ci2', c2 + 0.15, 0.25, (520, 560), 'tick', vol=0.75)
        s.act('pr2', c2 + 0.95, 0.30, (1420, 580), 'slap', vol=0.85)

    def paint(s, im, d, t):
        # Outer IDE window frame
        d.rounded_rectangle([72, 54, W - 72, H - 205], radius=14, fill=(22, 27, 34, 255), outline=(48, 54, 61, 255), width=2)
        d.rectangle([74, 108, W - 74, 110], fill=(48, 54, 61, 255))
        d.line([(1010, 110), (1010, H - 207)], fill=(48, 54, 61, 255), width=2)
        for idx, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
            d.ellipse([104 + idx * 28, 72, 120 + idx * 28, 88], fill=col + (255,))
        draw_str(im, 216, 70, 'ci/cleanroom-cc-16-agents  /  PR #409 Review', 'mono_b', 19, (139, 148, 158))

        # Left pane: CI build output
        logs = [
            (0.0,         '[PASS] 16-agent Rust C compiler (100,412 LOC)', (63, 185, 80)),
            (s.t1 + 0.15, '[PASS] vmlinux-6.9 boot -> login: root (0.42s)', (63, 185, 80)),
            (s.t1 + 0.55, '  info: docs/Appendix_D_Limitations.md (2 notes)', (139, 148, 158)),
            (s.t2 + 0.15, '[PASS] firefox/parser.cpp CVE (1999 -> 2026)', (88, 166, 255)),
            (s.t2 + 0.45, '  info: 27-year latent heap bug eliminated', (139, 148, 158)),
        ]
        ly = 148
        for ts, line, col in logs:
            if t >= ts:
                draw_str(im, 104, ly, line, 'mono_b' if '[PASS]' in line else 'mono', 22, col)
            ly += 56

        # Right pane: @skeptic inline PR comments
        draw_str(im, 1044, 140, 'REVIEWER: @skeptic  •  CHANGES REQUESTED', 'mono_b', 18, (248, 81, 73))
        cards = [
            (s.t1 + 0.95, 'ON: Appendix_D_Limitations.md:L48', '"I read the limitations."'),
            (s.t2 + 0.95, 'ON: parser.cpp (commit 1999-04-12)', '"27 years hidden? What’s the rush?"'),
        ]
        cy = 196
        for ts, hdr, body in cards:
            if t >= ts:
                u = eo(seg(t, ts, ts + 0.28), 3)
                al = int(255 * u)
                d.rounded_rectangle([1044, cy, 1808, cy + 158], radius=10,
                                    fill=(30, 24, 28, al), outline=(248, 81, 73, al), width=2)
                draw_str(im, 1072, cy + 22, hdr, 'mono', 18, (248, 129, 102, al))
                draw_str(im, 1072, cy + 72, body, 'serif_b', 34, (240, 246, 252, al))
            cy += 192


# ==============================================================================
# V06 (6/10): BRAUN VERNIER CALIPER — Ratcheting industrial gauge
# ==============================================================================

class V06(WorldScene):
    name, slug, variance = 'v06', 'VERNIER RATCHET', 6
    pitch = 'Braun gunmetal Vernier gauge whose orange INTELLIGENCE jaw ratchets rightward a hair before the needle touches it.'
    stealable = 'Precision mechanical Vernier gauge whose target carriage ratchets away on a pawl click before contact.'
    bg = (28, 31, 36)

    def build(s):
        c1 = s.cap('c1', 'And if it says it solved ten Erdős problems, somebody checked: it found them in the library.')
        c2 = s.cap('c2', 'And if Lean verifies every line, then Lean did the math.', lead=0.40)
        c3 = s.cap('c3', 'And if you ask what would count as understanding, you don’t understand the question.', lead=0.45)
        s.hold('end', 1.0)
        s.t1, s.t2, s.t3 = c1, c2, c3
        s.act('r1', c1 + 0.85, 0.25, (760, 420), 'tick', vol=1.05)
        s.act('r2', c2 + 0.75, 0.25, (1180, 420), 'tick', vol=1.10)
        s.act('r3', c3 + 0.85, 0.30, (1630, 420), 'clack', vol=1.15)

    def paint(s, im, d, t):
        # Brushed industrial housing + recessed Vernier track
        d.rounded_rectangle([96, 130, W - 96, 720], radius=22, fill=(38, 42, 49, 255), outline=(72, 78, 88, 255), width=2)
        draw_str(im, 148, 172, 'MODEL SK-44  /  INTELLIGENCE THRESHOLD CALIPER', 'mono_b', 20, (168, 174, 184))
        x0, x100 = 180, 1520
        d.rectangle([x0 - 20, 390, 1760, 466], fill=(18, 20, 24, 255), outline=(64, 70, 80, 255), width=2)

        for p in range(0, 105, 5):
            tx = int(x0 + (x100 - x0) * (p / 100.0))
            major = (p % 25 == 0)
            d.line([(tx, 390 - (28 if major else 14)), (tx, 390)], fill=(214, 210, 198, 255), width=3 if major else 1)
            if major:
                draw_str(im, tx, 326, str(p), 'mono_b', 20, (196, 192, 182), anchor='tc')
        draw_str(im, 1655, 326, '???', 'mono_b', 22, (234, 88, 12), anchor='tc')

        # Emerald needle advances: 10 -> 38 -> 72 -> 99
        needle_p = 12.0
        needle_p = lerp(needle_p, 38.0, eo(seg(t, s.t1 + 0.10, s.t1 + 0.85), 2))
        needle_p = lerp(needle_p, 72.0, eo(seg(t, s.t2 + 0.10, s.t2 + 0.75), 2))
        needle_p = lerp(needle_p, 98.5, eo(seg(t, s.t3 + 0.10, s.t3 + 0.85), 2))
        nx = int(x0 + (x100 - x0) * (needle_p / 100.0))

        # Orange threshold jaw ratchets ahead just before contact: 40 -> 74 -> 112 (off scale!)
        jaw_p = 40.0
        jaw_p = lerp(jaw_p, 74.0, eo(seg(t, s.t1 + 0.82, s.t1 + 1.15), 3))
        jaw_p = lerp(jaw_p, 99.5, eo(seg(t, s.t2 + 0.72, s.t2 + 1.05), 3))
        jaw_p = lerp(jaw_p, 113.5, eo(seg(t, s.t3 + 0.82, s.t3 + 1.18), 3))
        jx = int(x0 + (x100 - x0) * (jaw_p / 100.0))

        # Fill emerald measured bar up to needle
        d.rectangle([x0, 404, nx, 452], fill=(16, 185, 129, 230))

        def draw_pointers(dd, ss_):
            # Emerald needle below rail
            dd.polygon([(nx * ss_, 466 * ss_), ((nx - 22) * ss_, 548 * ss_), ((nx + 22) * ss_, 548 * ss_)], fill=(16, 205, 140, 255))
            # Braun-orange sliding jaw carriage
            dd.rounded_rectangle([(jx - 18) * ss_, 248 * ss_, (jx + 18) * ss_, 482 * ss_], radius=6 * ss_,
                                 fill=(234, 88, 12, 255), outline=(255, 224, 196, 255), width=2 * ss_)
        aa_layer(im, draw_pointers, 2)

        n_lbl = '10 ERDOS SOLVED' if t < s.t2 else ('LEAN 4: EVERY LINE' if t < s.t3 else 'DEFINE BAR?')
        j_lbl = 'NOVELTY BAR' if t < s.t1 + 0.85 else ('HUMAN PROOF BAR' if t < s.t2 + 0.75 else ('UNDERSTANDING' if t < s.t3 + 0.85 else 'INVALID QUESTION'))
        draw_str(im, nx, 566, n_lbl, 'mono_b', 19, (52, 218, 156), anchor='tc')
        draw_str(im, min(jx, 1665), 208, j_lbl, 'mono_b', 20, (251, 146, 60), anchor='tc')


# ==============================================================================
# V07 (7/10): AUTONOMOUS DISPATCH RADAR — 15 cities -> Neptune -> 1 block sneak
# ==============================================================================

class V07(WorldScene):
    name, slug, variance = 'v07', 'DISPATCH RADAR', 7
    pitch = 'Dark-navy autonomous radar zooming from 15 glowing cities to a Neptune inset and a 1-block sneak-walk trail.'
    stealable = 'Vector street-level radar zoom showing the rider dropping off 1 block early and sneaking around the corner.'
    bg = (9, 17, 30)

    def build(s):
        c1 = s.cap('c1', 'And if it’s fifteen cities, it’s only those cities.')
        c2 = s.cap('c2', 'And if it gives half a million rides a week, it has never driven me through a blizzard on Neptune.', lead=0.45)
        c3 = s.cap('c3', 'And if my house is in one of those cities, I have it drop me a block away.', lead=0.50)
        s.hold('end', 1.0)
        s.t1, s.t2, s.t3 = c1, c2, c3
        s.act('cities', c1 + 0.15, 0.30, (680, 420), 'tick', vol=0.80)
        s.act('neptune', c2 + 0.55, 0.30, (1480, 280), 'slap', vol=0.85)
        s.act('zoom_street', c3 + 0.10, 0.65, (960, 460), 'whoosh', dur=0.55, vol=0.75)

    def paint(s, im, d, t):
        EMER = (16, 185, 129, 255)
        AMB = (245, 158, 11, 255)
        zoom_u = eio(seg(t, s.t3 - 0.10, s.t3 + 0.55))

        if zoom_u < 0.98:
            # Macro network map view
            for gx in range(80, W, 96):
                d.line([(gx, 60), (gx, H - 190)], fill=(20, 36, 62, 255), width=1)
            for gy in range(60, H - 180, 96):
                d.line([(80, gy), (W - 80, gy)], fill=(20, 36, 62, 255), width=1)
            draw_str(im, 108, 78, 'AUTONOMOUS FLEET TELEMETRY  •  500,000 PAID RIDES / WEEK', 'mono_b', 21, EMER)

            pts = [(290, 490, 'PHOENIX'), (210, 340, 'SF'), (240, 430, 'LA'), (490, 520, 'AUSTIN'),
                   (680, 440, 'ATLANTA'), (750, 580, 'MIAMI'), (230, 210, 'SEATTLE'), (410, 360, 'DENVER'),
                   (530, 450, 'DALLAS'), (810, 260, 'BOSTON'), (320, 395, 'VEGAS'), (980, 240, 'LONDON'),
                   (1030, 320, 'PARIS'), (1160, 390, 'TOKYO'), (1120, 560, 'SINGAPORE')]
            for px, py, nm in pts:
                d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=(16, 185, 129, 48), outline=EMER, width=2)
                d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=EMER)
                draw_str(im, px + 12, py - 10, nm, 'mono_b', 14, (196, 232, 218))
            # Amber gerrymander box
            d.rounded_rectangle([168, 178, 1255, 625], radius=18, outline=AMB, width=3)
            draw_str(im, 186, 638, 'SKEPTIC GERRYMANDER: "ONLY THOSE 15 CITIES"', 'mono_b', 18, AMB)

            # Neptune blizzard telemetry inset
            if t >= s.t2 + 0.45:
                nu = eo(seg(t, s.t2 + 0.45, s.t2 + 0.78), 3)
                al = int(255 * nu)
                d.rounded_rectangle([1310, 150, 1820, 510], radius=14, fill=(14, 26, 48, al), outline=(96, 165, 250, al), width=2)
                draw_str(im, 1340, 178, 'REQUIRED EDGE CASE:', 'mono_b', 18, AMB[:3] + (al,))
                draw_str(im, 1340, 216, 'NEPTUNE BLIZZARD', 'disp', 48, (236, 244, 255, al))
                d.ellipse([1515, 298, 1615, 398], fill=(37, 99, 235, al), outline=(147, 197, 253, al), width=3)
                d.line([(1480, 362), (1650, 334)], fill=(191, 219, 254, al), width=5)
                draw_str(im, 1340, 428, 'TEMP: -214 C  |  WIND: 2,100 KM/H', 'mono', 17, (148, 182, 218, al))
                draw_str(im, 1340, 460, 'COMPLETED RIDES: 0  [AHA!]', 'mono_b', 18, (248, 113, 113, al))

        if zoom_u > 0.05:
            # Street-level zoom: 1 block drop-off + sneak-walk footsteps around corner to MY HOUSE
            al = int(255 * zoom_u)
            d.rectangle([0, 0, W, H], fill=(9, 17, 30, al))
            draw_str(im, 120, 84, 'STREET-LEVEL LIVE RIDE  •  PASSENGER: SKEPTIC  •  DRIVER: NONE', 'mono_b', 21, EMER[:3] + (al,))
            # City blocks + avenues
            for bx in (180, 740, 1300):
                for by in (165, 485):
                    d.rounded_rectangle([bx, by, bx + 460, by + 230], radius=12, fill=(17, 30, 52, al), outline=(34, 56, 92, al), width=2)
            # Emerald route line stopping at corner 1 block early
            car_u = eo(seg(t, s.t3 + 0.35, s.t3 + 1.25), 3)
            cx_car = int(lerp(240, 680, car_u))
            d.line([(200, 438), (cx_car, 438)], fill=EMER[:3] + (al,), width=8)
            d.rounded_rectangle([cx_car - 26, 420, cx_car + 26, 456], radius=8, fill=EMER[:3] + (al,))
            draw_str(im, 680, 372, 'DROP-OFF PIN: 1 BLOCK EARLY', 'mono_b', 20, EMER[:3] + (al,), anchor='tc')

            # Sneak-walk amber dotted footsteps around the corner into MY HOUSE
            walk_u = seg(t, s.t3 + 1.25, s.t3 + 2.45)
            steps = [(710, 438), (760, 438), (810, 438), (855, 438), (885, 470), (885, 515), (885, 560), (935, 585), (990, 585)]
            n_show = int(walk_u * len(steps))
            for sx, sy in steps[:n_show]:
                d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=AMB[:3] + (al,))
            d.rounded_rectangle([1015, 535, 1235, 635], radius=10, fill=(44, 34, 18, al), outline=AMB[:3] + (al,), width=3)
            draw_str(im, 1125, 572, 'MY HOUSE', 'disp', 38, AMB[:3] + (al,), anchor='tc')
            if walk_u > 0.3:
                draw_str(im, 885, 650, '(walk last block on foot so neighbors do not see)', 'mono_b', 18, AMB[:3] + (al,), anchor='tc')


# ==============================================================================
# V08 (8/10): RIGGED STATE MACHINE — All outcomes wire into [DOESN'T COUNT]
# ==============================================================================

class V08(WorldScene):
    name, slug, variance = 'v08', 'RIGGED FLOWCHART', 8
    pitch = 'Clean architectural flowchart where every branch routes to [DOESN\'T COUNT], which then flips to [YOU\'RE WELCOME].'
    stealable = 'Pre-wired double-bind diagram proving visually that 100% of outcomes route to the same box before flipping to credit.'
    bg = (236, 239, 243)
    cap_bg = (20, 24, 30)

    def build(s):
        c1 = s.cap('c1', 'And if the idea is familiar, it copied.')
        c2 = s.cap('c2', 'And if the idea is unfamiliar, it hallucinated.', lead=0.35)
        c3 = s.cap('c3', 'I was only pushing the industry to do better.', lead=0.45)
        c4 = s.cap('c4', 'So really, you’re welcome.', dur=2.6, lead=0.30)
        s.hold('end', 1.0)
        s.ts = [c1, c2, c3, c4]
        s.act('w1', c1 + 0.15, 0.25, (480, 360), 'tick', vol=0.85)
        s.act('w2', c2 + 0.15, 0.25, (1440, 360), 'tick', vol=0.85)
        s.act('flip', c3 + 0.25, 0.35, (960, 660), 'clack', vol=1.15)

    def paint(s, im, d, t):
        DARK = (24, 28, 36, 255)
        CRIM = (208, 46, 38, 255)
        EMER = (16, 152, 104, 255)

        # Top source node: Protein discovery
        d.rounded_rectangle([640, 74, 1280, 162], radius=14, fill=DARK)
        draw_str(im, 960, 102, 'CANDIDATE SCIENTIFIC DISCOVERY', 'mono_b', 24, (244, 246, 248), anchor='tc')

        branches = [
            (340,  'IF FAMILIAR',    'IT COPIED',          s.ts[0]),
            (755,  'IF UNFAMILIAR',  'IT HALLUCINATED',    s.ts[1]),
            (1165, 'HELPS HUMANS',   'WHAT WAS THE POINT?', s.ts[1] + 0.5),
            (1580, 'REPLACES LAB',   'HOW DARE YOU?',      s.ts[1] + 0.7),
        ]
        flipped = (t >= s.ts[2] + 0.25)
        wire_col = EMER if flipped else CRIM

        def wires(dd, ss_):
            for bx, _, _, t_act in branches:
                active = (t >= t_act)
                c_top = (64, 72, 86, 255) if active else (180, 186, 196, 255)
                c_bot = wire_col if active else (180, 186, 196, 255)
                dd.line([(960 * ss_, 162 * ss_), (bx * ss_, 268 * ss_)], fill=c_top, width=3 * ss_)
                dd.line([(bx * ss_, 446 * ss_), (960 * ss_, 578 * ss_)], fill=c_bot, width=4 * ss_)
        aa_layer(im, wires, 2)

        for bx, cond, verdict, t_act in branches:
            active = (t >= t_act)
            d.rounded_rectangle([bx - 178, 268, bx + 178, 446], radius=12, fill=(255, 255, 255, 255),
                                outline=(wire_col if active else (176, 182, 192, 255)), width=3)
            draw_str(im, bx, 296, cond, 'mono_b', 20, (90, 98, 110), anchor='tc')
            d.line([(bx - 140, 338), (bx + 140, 338)], fill=(226, 230, 236, 255), width=2)
            draw_str(im, bx, 366, verdict, 'texs_b', 25, (wire_col if active else (150, 156, 166, 255)), anchor='tc')

        # Universal sink node that flips in place from [DOESN'T COUNT] to [YOU'RE WELCOME]
        sink_fill = EMER if flipped else CRIM
        sink_txt = 'MY TOUGH LOVE  •  YOU’RE WELCOME' if (t >= s.ts[3]) else ('I PUSHED THEM TO DO BETTER' if flipped else 'VERDICT: DOESN’T COUNT  (100% OF PATHS)')
        d.rounded_rectangle([510, 578, 1410, 704], radius=16, fill=sink_fill)
        draw_str(im, 960, 622, sink_txt, 'disp', 48, (255, 252, 246), anchor='tc')


# ==============================================================================
# V09 (9/10): FINANCIAL IPO TERMINAL — $33B curve + -1.8% loupe & quote rewrite
# ==============================================================================

class V09(WorldScene):
    name, slug, variance = 'v09', 'IPO TERMINAL', 9
    pitch = 'Bloomberg-black market terminal with an 8x zoom loupe on a tiny -1.8% Riemann blip and live 2023 quote rewrite.'
    stealable = '8x red magnifier loupe isolating a microscopic -1.8% blip on a vertical $33B/IPO growth chart.'
    bg = (7, 9, 12)

    def build(s):
        c1 = s.cap('c1', 'And if it’s thirty-three billion dollars, revenue isn’t profit.')
        c2 = s.cap('c2', 'And if it’s the biggest IPO in history, the stock fell the day it proved Riemann.', lead=0.45)
        c3 = s.cap('c3', 'And if you find where I said otherwise, that was before the improvements.', lead=0.45)
        s.hold('end', 1.0)
        s.t1, s.t2, s.t3 = c1, c2, c3
        s.act('arr', c1 + 0.15, 0.30, (420, 300), 'tick', vol=0.80)
        s.act('loupe', c2 + 0.55, 0.35, (1245, 250), 'slap', vol=0.95)
        s.act('rewrite', c3 + 0.35, 0.45, (960, 660), 'tick', vol=0.85)

    def paint(s, im, d, t):
        AMB = (255, 168, 18, 255)
        GRN = (0, 212, 106, 255)
        ALR = (255, 62, 52, 255)
        # Top Bloomberg terminal bar
        d.rectangle([0, 0, W, 52], fill=(20, 24, 32, 255))
        draw_str(im, 42, 14, 'AI SECTOR INDEX  |  ARR: $33,000,000,000 (+240% YoY)  |  RECORD S-1 IPO', 'mono_b', 20, AMB)

        # Chart box
        d.rounded_rectangle([72, 82, W - 72, 515], radius=10, fill=(12, 16, 22, 255), outline=(36, 44, 58, 255), width=2)
        for gy in range(145, 490, 80):
            d.line([(96, gy), (W - 96, gy)], fill=(22, 28, 38, 255), width=1)
        draw_str(im, 108, 108, '$33B ARR', 'disp', 92, GRN)
        if t >= s.t1 + 0.35:
            draw_str(im, 485, 142, '// SKEPTIC NOTE: REVENUE != PROFIT', 'mono_b', 24, ALR)

        # Ascending IPO curve with tiny 1-day -1.8% notch at x=1245
        pts = [(120, 470), (360, 442), (620, 392), (880, 318), (1120, 232), (1215, 182), (1245, 198), (1380, 140), (1760, 108)]

        def curve(dd, ss_):
            dd.line([(x * ss_, y * ss_) for x, y in pts], fill=GRN, width=5 * ss_)
            if t >= s.t2 + 0.45:
                # 8x red magnifier loupe around (1245, 198)
                cx, cy, r = 1245 * ss_, 198 * ss_, 74 * ss_
                dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(28, 12, 14, 235), outline=ALR, width=4 * ss_)
                dd.line([(1195 * ss_, 168 * ss_), (1245 * ss_, 226 * ss_), (1295 * ss_, 154 * ss_)], fill=ALR, width=6 * ss_)
        aa_layer(im, curve, 2)
        if t >= s.t2 + 0.45:
            draw_str(im, 1245, 290, 'RIEMANN PROOF DAY: -1.8% DIP!', 'mono_b', 20, ALR, anchor='tc')

        # Bottom commentator archive live rewrite panel
        d.rounded_rectangle([72, 542, W - 72, 742], radius=10, fill=(14, 18, 25, 255), outline=(44, 52, 68, 255), width=2)
        draw_str(im, 104, 564, 'COMMENTATOR ARCHIVE  •  POST #2023-08-14', 'mono_b', 18, AMB)
        rw_u = seg(t, s.t3 + 0.25, s.t3 + 0.85)
        old_col = (110, 118, 130, 255) if rw_u > 0.2 else (238, 242, 248, 255)
        w_old = draw_str(im, 104, 608, '"AI is a parlor trick that will never ship real math or software."', 'serif', 34, old_col)
        if rw_u > 0.15:
            d.line([(104, 628), (104 + int(w_old * min(1.0, rw_u * 1.4)), 628)], fill=ALR, width=4)
        if rw_u > 0.45:
            al = int(255 * seg(rw_u, 0.45, 1.0))
            draw_str(im, 104, 668, 'AMENDED: "Written before the improvements I pushed them to build."',
                     'mono_b', 23, (0, 212, 106, al))


# ==============================================================================
# V10 (10/10): BLACK-VOID MONOLOGUE — Margin telemetry + 1.6s silent gutter
# ==============================================================================

class V10(WorldScene):
    name, slug, variance = 'v10', 'BLACK VOID GUTTER', 10
    pitch = 'Pure black theatre void: quiet left-margin machine telemetry, zero boxes, and a 1.6s silent hold before the turn.'
    stealable = 'Stark black void where tiny left-margin facts accumulate silently before a 1.6s dead-silent gutter hold.'
    bg = (5, 5, 7)
    diegetic_text = True

    def build(s):
        c1 = s.cap('c1', 'And if people benefit, I never said otherwise.')
        c2 = s.cap('c2', 'I was only pushing the industry to do better.', lead=0.35)
        s.hold('gutter', 1.60)
        c3 = s.cap('c3', 'So really,', dur=1.9)
        c4 = s.cap('c4', 'you’re welcome.', dur=2.6, lead=0.15)
        s.hold('end', 1.1)
        s.ts = [c1, c2, c3, c4]
        for i in range(6):
            s.snd(0.25 + i * 0.65, 'tick', vol=0.45)
        s.act('turn', c4 + 0.05, 0.25, (960, 560), 'tick', vol=0.55)

    def paint(s, im, d, t):
        # Quiet factual machine telemetry column on far left
        telem = [
            (0.20, 'erdos_solved      10'),
            (0.85, 'lean_sorries      0 / 17,000,000'),
            (1.50, 'swe_bench         97.0%'),
            (2.15, 'firefox_cves      271'),
            (2.80, 'driverless_wk     500,000'),
            (3.45, 'annual_revenue    $33,000,000,000'),
        ]
        for idx, (ts, row) in enumerate(telem):
            if t >= ts:
                al = int(175 * seg(t, ts, ts + 0.35))
                draw_str(im, 84, 120 + idx * 42, row, 'mono', 19, (124, 142, 158, al))

        # Single centered human voice in pure dark space (vanishes completely during the 1.60s silent gutter!)
        c1, c2, c3, c4 = s.ts
        g0 = s.cue['c2_end']
        if c1 <= t < s.cue['c1_end']:
            al = int(255 * min(seg(t, c1, c1 + 0.25), 1.0 - seg(t, s.cue['c1_end'] - 0.22, s.cue['c1_end'])))
            draw_str(im, 1060, 495, 'And if people benefit, I never said otherwise.', 'serif', 50, (240, 236, 226, al), anchor='cc')
        elif c2 <= t < g0:
            al = int(255 * min(seg(t, c2, c2 + 0.25), 1.0 - seg(t, g0 - 0.22, g0)))
            draw_str(im, 1060, 495, 'I was only pushing the industry to do better.', 'serif', 50, (240, 236, 226, al), anchor='cc')
        elif t >= c3:
            al1 = int(255 * seg(t, c3, c3 + 0.30))
            draw_str(im, 1060, 455, 'So really,', 'serif', 52, (214, 210, 200, al1), anchor='cc')
            if t >= c4:
                al2 = int(255 * seg(t, c4, c4 + 0.32))
                draw_str(im, 1060, 542, 'you’re welcome.', 'serif_i', 68, (250, 246, 236, al2), anchor='cc')


def variants():
    return [V01, V02, V03, V04, V05, V06, V07, V08, V09, V10]
