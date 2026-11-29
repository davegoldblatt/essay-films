"""Act one: the night it happened. S01 to S07."""
from base import *

CRAY, CRAY2, CRAYR, PENC = (224, 84, 28), (58, 72, 176), (214, 36, 40), (62, 62, 70)
GRN = (40, 214, 136)


def acc(v):
    return ei(v, 2)


def soft_rect():
    a = np.zeros((64, 64, 4), np.uint8)
    m = np.zeros((64, 64), np.uint8)
    m[12:52, 12:52] = 255
    a[..., 3] = cv2.GaussianBlur(m, (0, 0), 5)
    return a


SOFT = soft_rect()


def shadow_rect(fr, C, x0, y0, x1, y1, rot=0.0, op=0.5, m=26):
    w, h = x1 - x0 + 2 * m, y1 - y0 + 2 * m
    M = C @ R(rot) @ T(x0 - m, y0 - m) @ S(w / 40.0, h / 40.0) @ T(-12, -12)
    blit(fr, SOFT, M, op)


def tape(txt, size=38, s=1.4):
    t = text(txt, 'mono_b', size, (120, 240, 170), s=s, track=1)
    w, h = int(t.a.shape[1] + 30 * s), int(size * s * 1.7)
    im = Image.new('RGBA', (w, h), (14, 26, 22, 255))
    ImageDraw.Draw(im).rectangle([0, 0, w - 1, h - 1], outline=(60, 150, 104, 255), width=max(1, int(2 * s)))
    P.paste(im, t, 15 * s + t.ax, h / 2 - size * s * 0.62 + t.ay)
    return with_shadow(from_pil(im, s), 6, 0.5)


class Open:
    """objects of the opening; S02 starts from S01's final state"""

    def __init__(s):
        im, _ = P.lined_pad(620, 800, 1.0)
        s.pad = with_shadow(from_pil(im, 1.0, 0, 0), 12, 0.5)
        im, _ = P.sheet(1040, 700, 1.0, seed=31, tint=(234, 216, 150))
        s.kid = with_shadow(from_pil(im, 1.0, 0, 0), 12, 0.5)
        s.PO, s.KO = (-900, -520, -4), (-330, -360, 5)
        s.notes = [(HandText('Unique Games ?', 'hand_b', 64, PENC), 100, 66),
                   (HandText('gap  vs  soundness', 'hand', 52, PENC), 110, 170),
                   (HandText('noise test + long code', 'hand', 48, PENC), 100, 262),
                   (HandText('barrier here', 'hand', 48, PENC), 150, 352),
                   (HandText('try again.', 'hand_b', 56, PENC), 100, 498)]
        s.A = HandText('Mommy, I heard you got cooked!', 'kid', 76, CRAY, maxw=940, lead=1.05, jitter=3, seed=1)
        s.B = HandText('I heard that a robot solved the math problem you worked on for your whole career!', 'kid', 55,
                       CRAY2, maxw=940, lead=1.06, jitter=3, seed=2)
        s.Cc = HandText('OOF!', 'kid', 250, CRAYR)
        s.Ap, s.Bp, s.Cp = (54, 30), (54, 222), (330, 400)

    def bake_pad(s, pl):
        ox, oy, r = s.PO
        place(pl.img, pl.M, s.pad, ox, oy, r)
        for ht, lx, ly in s.notes:
            x, y = loc(ox, oy, r, lx, ly)
            ht.draw(pl.img, pl.M, x, y, 1.0, r - 2)
        Stroke([p_line(*loc(ox, oy, r, 140, 398), *loc(ox, oy, r, 400, 372), amp=3, seed=4)], PENC, 4).draw(pl.img, pl.M, 1.0)

    def bake_kid(s, pl):
        ox, oy, r = s.KO
        place(pl.img, pl.M, s.kid, ox, oy, r)
        for ht, (lx, ly), rr in ((s.A, s.Ap, 0), (s.B, s.Bp, 0), (s.Cc, s.Cp, -7)):
            x, y = loc(ox, oy, r, lx, ly)
            ht.draw(pl.img, pl.M, x, y, 1.0, r + rr)


class S01(Base):
    name, slug, fin = 's01', 'OCTOBER 6, 2026', 0.0

    def build(s):
        o = Open()
        s.at(-1, o.bake_pad)
        s.at(-1, lambda pl: place(pl.img, pl.M, tool('pencil'), -470, -150, 58))
        s.hold('dark', 1.5)
        s.snd(0.9, 'lamp')
        c1 = s.cap('c1', "On the night of October 6, Scott Aaronson's nine-year-old son walked up to his mom,")
        c2 = s.cap('c2', 'the complexity theorist Dana Moshkovitz, and said:')
        ox, oy, r = o.KO
        s.mv(o.kid, c2 + 0.5, 0.8, (ox + 900, oy + 760, 17), (ox, oy, r), snd='slide')
        tA, tB, tC = s.hold('A', 3.4), s.hold('B', 6.3), s.hold('C', 3.8)
        for ht, (lx, ly), rr, t0, d, ang in ((o.A, o.Ap, 0, tA + 0.1, 1.9, -40), (o.B, o.Bp, 0, tB + 0.1, 4.0, -40),
                                             (o.Cc, o.Cp, -7, tC + 0.5, 0.55, -30)):
            x, y = loc(ox, oy, r, lx, ly)
            s.write(t0, d, ht, x, y, r + rr, tool='crayon', ang=ang, vol=1.3 if ht is o.Cc else 1.0)
        s.shakes.append((tC + 1.05, 8))
        s.key(0, -190, -70, 0.90)
        s.key(c2 + 0.3, -170, -60, 0.93)
        s.key(tA + 0.3, 150, 40, 0.98)
        s.key(tC, 150, 46, 1.0)
        s.key(s.dur, 150, 50, 1.03)

    def lamp_gain(s, t):
        return 0.0 if t < 0.9 else 1.0 if t < 0.98 else 0.25 if t < 1.05 else 1.0


class S02(Base):
    name, slug, fin = 's02', 'EARLIER THAT DAY', 0.0
    rect, lamp_r = (-1650, -950, 1650, 950), (1500, 1000)

    def build(s):
        o = Open()
        s.at(-1, o.bake_pad)
        s.at(-1, o.bake_kid)
        c1 = s.cap('c1', 'Earlier that day, an unreleased internal OpenAI model, rumored to be named "Aeon,"')
        c2 = s.cap('c2', 'had dumped 722 math papers across 372 open-problem families onto the table,')
        s.hold('rain', 2.0)
        c3 = s.cap('c3', "knocking over Subhash Khot's Unique Games Conjecture, a problem Dana had spent years building machinery toward,")
        c4 = s.cap('c4', 'somewhere in the middle of the pile.')
        s.hold('end', 1.7)
        vs = [P.math_paper(i, 1.6) for i in range(8)]
        ugc = P.math_paper(4, 2.6, special=True)
        rng = np.random.default_rng(722)
        U = s.U = (430, -90)
        s.land = []
        for i in range(722):
            tl = c1 + 1.3 + i * 0.4 if i < 5 else c2 + 0.1 + (c3 - c2 + 0.5) * ((i - 5) / 716.0) ** 0.8
            if i == 300:
                s.mv(ugc, tl - 0.36, 0.36, (U[0], U[1] - 50, -6, 2.4), (U[0], U[1], 7, 1.4), bake=False, ease=acc, fade=0.1, snd=None)
            else:
                while True:
                    x = float(np.clip(rng.normal(0, 720), -1560, 1560))
                    y = float(np.clip(rng.normal(0, 420), -880, 880))
                    if i < 300 or not (abs(x - U[0]) < 250 and abs(y - U[1]) < 320):
                        break
                r = float(rng.normal(0, 22))
                s.mv(vs[i % 8], tl - 0.34, 0.34, (x + rng.normal(0, 30), y - 40, r - rng.normal(0, 14), 2.5), (x, y, r, 1.4),
                     ease=acc, fade=0.1, snd=None)
            s.land.append(tl)
            if i % 6 == 0 or i < 5:
                s.snd(tl, 'paper', vol=0.9 if i < 5 else 0.4)
        s.stroke(c4 + 0.15, 0.9, Stroke([p_ellipse(U[0], U[1], 182, 218, amp=5, seed=3)], P.RED, 10), tool='marker', bake=False)
        s.key(0, 150, 50, 1.03)
        s.key(c1 + 0.3, 150, 50, 1.03)
        s.key(c1 + 2.2, 0, 0, 0.60)
        s.key(c3 + 0.3, 0, 0, 0.585)
        s.key(c3 + 3.6, U[0], U[1] + 40, 1.75)
        s.key(s.dur, U[0], U[1] + 40, 1.84)

    def over(s, fr, t):
        op = min(seg(t, s.land[0] - 0.3, s.land[0]), 1 - seg(t, s.cue['c3'] + 0.2, s.cue['c3'] + 0.9))
        if op > 0:
            n = bisect.bisect_right(s.land, t)
            draw_num(fr, '%03d' % n, W / 2 - 250, 34, 88, op=op)
            place(fr, IDENT, hud_sprite('OF 722 MATH PAPERS', 'mono_b', 30, (244, 239, 230)), W / 2 - 226, 52, op=op, shoff=(0, 2))
            place(fr, IDENT, hud_sprite('372 OPEN-PROBLEM FAMILIES', 'mono', 24, (200, 196, 186)), W / 2 - 226, 96, op=op, shoff=(0, 2))


class S03(Base):
    name, slug, fin = 's03', 'THE PROOF', 0.35
    rect = (-1300, -800, 1300, 800)

    def build(s):
        pg, A = P.ugc_page(1.5)
        ox, oy, r = -760, -640, -2
        s.bake(-1, pg, ox, oy, r)
        L = lambda lx, ly: loc(ox, oy, r, lx, ly)
        blank = P.sticky('', 1.5, 330, 200)
        c1 = s.cap('c1', 'Dana sat down to read the proof and texted Scott that *"it read like someone wrote it on psychedelics."*')
        s.mv(P.phone('text', 2.0), c1 + 1.2, 0.6, (1500, -200, 22), (690, -300, 5), snd='buzz')
        c2 = s.cap('c2', "It dropped famous theorem names without explaining why known impossibility barriers didn't bite,")
        for i, (x0, y0, x1, y1) in enumerate(A['bold']):
            cx, cy = L((x0 + x1) / 2, (y0 + y1) / 2)
            s.stroke(c2 + 0.5 + i * 0.7, 0.5, Stroke([p_ellipse(cx, cy, (x1 - x0) / 2 + 24, 27, amp=2.5, seed=i)], PENC, 3.5), tool='pencil')
        s.mv(blank, c2 + 2.5, 0.3, (400, -260, 10, 1.5), (340, -150, 3), ease=acc, snd='slap')
        s.write(c2 + 3.0, 1.5, HandText("why don't the barriers bite??", 'hand_b', 50, PENC, maxw=290, lead=0.95), 202, -236, 3)
        c3 = s.cap('c3', 'stuffed the bibliography with irrelevant citations,')
        for j, i in enumerate((1, 3, 4, 6)):
            y = 1032 + i * 21 + 4
            s.stroke(c3 + 0.5 + j * 0.42, 0.3, Stroke([p_line(*L(118, y), *L(118 + 600 + 60 * (i % 3), y - 3), amp=2, seed=i)], PENC, 4), tool='pencil')
        c4 = s.cap('c4', 'and skipped the natural half-space code everyone expected in favor of a bizarre recursive noise-test gadget she called *"alien craziness."*')
        fx, fy = L(450, 782)
        s.stroke(c4 + 1.6, 1.0, Stroke([p_ellipse(fx, fy, 205, 172, amp=5, seed=9)], PENC, 4.5), tool='pencil')
        s.mv(blank, c4 + 2.9, 0.3, (460, 60, -10, 1.5), (400, 150, -3), ease=acc, snd='slap')
        s.write(c4 + 3.4, 1.4, HandText('alien craziness', 'hand_b', 62, PENC, maxw=290, lead=0.95), 262, 80, -3)
        c5 = s.cap('c5', "The prose was such a wreck that Dana couldn't read the paper on her own.")
        c6 = s.cap('c6', 'She had to feed the manuscript into GPT-6 Astra and ask it to piece together what its locked-up older sibling had actually done.')
        s.hold('end', 1.2)
        bar = np.zeros((12, 8, 4), np.uint8)
        g = np.exp(-((np.arange(12) - 5.5) / 2.2) ** 2)[:, None]
        bar[..., 0], bar[..., 1], bar[..., 2] = (30 * g).astype(np.uint8), (190 * g).astype(np.uint8), (110 * g).astype(np.uint8)
        t0, t1 = c5 + 1.2, c6 + 2.2
        s.snd(t0, 'scan', dur=t1 - t0)

        def scan(fr, C, t):
            if t0 <= t <= t1:
                yy = lerp(0, 1200, seg(t, t0, t1))
                M = C @ T(ox, oy) @ R(r) @ T(0, yy - 60) @ S(900 / 8.0, 10)
                blit(fr, bar, M, 1.0, add=True)
        s.live.append(scan)
        for j, (txt, lx, ly, rr) in enumerate((('ASTRA: WHY THIS WORKS', 530, 420, 2), ('ASTRA: WHAT THE GADGET DOES', 560, 668, -2),
                                               ('ASTRA: WHICH CITES MATTER', 520, 1008, 1))):
            x, y = L(lx, ly)
            tt = c6 + 2.5 + j * 0.75
            s.mv(tape(txt), tt, 0.26, (x + 30, y - 50, rr + 6, 1.4), (x, y, rr + r), ease=acc, snd='slap')
        s.key(0, -50, -330, 0.98)
        s.key(c2 - 0.2, -50, -330, 1.0)
        s.key(c2 + 1.0, -170, -110, 1.12)
        s.key(c3 - 0.2, -170, -110, 1.12)
        s.key(c3 + 0.8, -170, 400, 1.12)
        s.key(c4, -170, 400, 1.12)
        s.key(c4 + 1.3, -140, 235, 1.06)
        s.key(c5, -140, 235, 1.06)
        s.key(c5 + 1.5, -120, 70, 0.76)
        s.key(s.dur, -120, 70, 0.79)


class S04(Base):
    name, slug, fin = 's04', 'NOVEMBER 20, 2026', 0.5

    def build(s):
        sl, A = P.slide_handout(1.5)
        s.bake(-1, sl, -900, -430, -3)
        off, on = P.phone('off', 2.0), P.phone('notif', 2.0)
        px, py, pr = 560, -60, 4
        c1 = s.cap('c1', 'Six weeks later, on November 20, Fields Medalist James Maynard was in China')
        s.cap('c1b', "for a conference celebrating the 200th anniversary of Bernhard Riemann's birth.")
        c2 = s.cap('c2', 'He was scheduled the next morning to give a talk titled *"The Riemann Hypothesis: Past, Present, and Future."*')
        c3 = s.cap('c3', 'Back in his hotel room after the opening dinner, he checked his phone')
        c4 = s.cap('c4', 'and saw that Anthropic mathematician Levent Alpöge and Claude')
        s.cap('c4b', 'had just released a 17-million-line formal proof of the 167-year-old Riemann Hypothesis')
        c5 = s.cap('c5', 'with no human paper attached. *"Just this Lean code,"* as Maynard put it.')
        s.hold('end', 1.0)
        tb = c3 + 1.5
        s.snd(tb, 'buzz')

        def ph(fr, C, t):
            if t < tb:
                place(fr, C, off, px, py, pr)
            else:
                k = 7 * math.exp(-(t - tb) * 4.5) * math.sin((t - tb) * 150)
                place(fr, C, on, px + k, py, pr + k * 0.08)
        s.live.append(ph)
        s.tb = tb
        s.glow = (px, py)
        s.key(0, -260, -110, 0.94)
        s.key(c2 - 0.2, -280, -110, 0.97)
        s.key(c2 + 1.2, -420, -90, 1.14)
        s.key(c3, -420, -90, 1.14)
        s.key(c3 + 1.4, 480, 60, 1.2)
        s.key(c4, 520, 70, 1.3)
        s.key(c4 + 1.6, 560, 75, 1.5)
        s.key(s.dur, 560, 80, 1.56)


def _s04_light(s, t):
    L = Desk.light(s, t)
    if t >= s.tb:
        L['lamps'].append((s.glow[0], s.glow[1], 330, 440, (0.2, 0.25, 0.34)))
    return L


S04.light = _s04_light


class S05(Base):
    name, slug, fin = 's05', '17,000,000 LINES', 0.0
    rect, lamp_r = (-1100, -800, 2500, 800), (1500, 1000)

    def build(s):
        s.tiles = []
        for sd in (0, 1):
            tl = P.fanfold(1.0, seed=sd)
            tl.b = cv2.blur(tl.a, (1, 121))
            s.tiles.append(tl)
        sl, A = P.slide_handout(1.5)
        SO = (1250, -330, -3)
        s.bake(-1, sl, *SO)
        s.hold('run', 5.2)
        c1 = s.cap('c1', 'Verified by the next night,')
        c2 = s.cap('c2', 'and compressed to a verified 76,000-line version this past Thursday.')
        c3 = s.cap('c3', "Maynard's slides were out of date before breakfast.")
        s.hold('end', 2.6)
        s.tr0, s.tdec, s.tstop = 0.3, c1 - 1.5, c1 - 0.15
        ts = np.arange(0, s.dur + 0.1, 1 / 120.0)
        v = np.array([s.speed(t) for t in ts])
        s.ts, s.off = ts, np.cumsum(v) / 120.0
        s.snd(s.tr0, 'printer', dur=s.tstop - s.tr0)
        big = P.stamp_mark('VERIFIED', P.GREEN, 86, s=1.5, seed=3)
        s.stamp(c1 + 0.3, big, 40, -60, -8, bake=False, shake=10)
        s.tc = c2 + 0.5
        s.snd(s.tc, 'whoosh', dur=0.8)
        s.stamp(c2 + 2.1, P.stamp_mark('VERIFIED', P.GREEN, 44, s=1.5, seed=5), -130, 150, 5, bake=False)
        s.live.insert(0, s.strip)
        f = font('texs_b', 56)
        hx0, hx1 = 104 + f.getlength('The Riemann '), 104 + f.getlength('The Riemann Hypothesis')
        Ls = lambda lx, ly: loc(SO[0], SO[1], SO[2], lx, ly)
        s.stroke(c3 + 1.0, 0.35, Stroke([p_line(*Ls(hx0 - 8, 160), *Ls(hx1 + 10, 154), amp=3, seed=2)], P.RED, 9), tool='marker')
        x, y = Ls(hx0 + 10, 30)
        s.write(c3 + 1.55, 0.8, HandText('THEOREM', 'marker', 62, P.RED), x, y, SO[2] - 4, tool='marker')
        s.key(0, 0, 20, 0.92)
        s.key(c1, 0, 10, 0.97)
        s.key(c3 - 0.05, 0, 10, 0.99)
        s.key(c3 + 0.5, 1720, -20, 1.12)
        s.key(s.dur, 1720, -20, 1.17)

    def speed(s, t):
        return 7600.0 * ss(seg(t, s.tr0, s.tr0 + 1.6)) * (1 - ss(seg(t, s.tdec, s.tstop)))

    def ext(s, t):
        e = eio(seg(t, s.tc, s.tc + 0.8))
        return lerp(-1000, -330, e), lerp(1000, 300, e)

    def strip(s, fr, C, t):
        o = -float(np.interp(t, s.ts, s.off))
        m = cl(s.speed(t) / 2600.0)
        top, bot = s.ext(t)
        M0 = C @ R(2)
        shadow_rect(fr, M0, -380, top, 380, bot, op=0.55)
        k0, k1 = int(math.floor((top - o) / 720)), int(math.floor((bot - o) / 720))
        for k in range(k0, k1 + 1):
            y0 = k * 720 + o
            a, b = max(top, y0), min(bot, y0 + 720)
            if b - a < 1:
                continue
            tl = s.tiles[k % 2]
            r0, r1 = int(a - y0), int(b - y0)
            M = M0 @ T(-380, a)
            if m < 0.999:
                blit(fr, tl.a[r0:r1], M)
            if m > 0.001:
                blit(fr, tl.b[r0:r1], M, m)

    def post(s, fr, t):
        c3 = s.cue['c3']
        if c3 - 0.05 < t < c3 + 0.5:
            dx = abs(xf(s.camera(t), 0, 0)[0] - xf(s.camera(t - 1 / 30.0), 0, 0)[0])
            k = int(dx * 0.6)
            if k > 2:
                fr = cv2.blur(fr, (k, 1))
        return fr

    def over(s, fr, t):
        c1, c2, c3 = s.cue['c1'], s.cue['c2'], s.cue['c3']
        op = min(seg(t, 0.3, 0.7), 1 - seg(t, c3 - 0.2, c3 + 0.1))
        if op <= 0:
            return
        n = 17000000 * eio(seg(t, s.tr0, s.tstop))
        if t > s.tc:
            n = lerp(17000000, 76000, eo(seg(t, s.tc, s.tc + 0.8), 4))
        done = t >= s.tstop
        draw_num(fr, '{:,}'.format(int(n)), W / 2 - 420, 400, 84, (116, 232, 160) if done else (244, 239, 230), op=op)
        place(fr, IDENT, hud_sprite('LINES OF LEAN', 'mono_b', 30, (244, 239, 230), 'tr'), W / 2 - 424, 510, op=op, shoff=(0, 2))


def make_maze(cols, rows, seed):
    rng = np.random.default_rng(seed)
    seen = np.zeros((rows, cols), bool)
    opened = set()
    stack = [(0, rows // 2)]
    seen[rows // 2, 0] = True
    while stack:
        x, y = stack[-1]
        nb = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < cols and 0 <= y + dy < rows and not seen[y + dy, x + dx]]
        if not nb:
            stack.pop()
            continue
        n = nb[int(rng.integers(len(nb)))]
        opened.add(frozenset(((x, y), n)))
        seen[n[1], n[0]] = True
        stack.append(n)
    return opened


def maze_path(opened, a, b):
    prev, q = {a: None}, [a]
    while q:
        c = q.pop(0)
        if c == b:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if n not in prev and frozenset((c, n)) in opened:
                prev[n] = c
                q.append(n)
    out, c = [], b
    while c is not None:
        out.append(c)
        c = prev[c]
    return out[::-1]


class S06(Base):
    name, slug, fin = 's06', 'TASTE', 0.5
    lamp_r = (1000, 640)

    def build(s):
        cols, rows, cs, sc = 32, 15, 50, 1.4
        ox, oy = -800, -470
        opened = make_maze(cols, rows, 11)
        im = P.paper_tex(int(1600 * sc), int(750 * sc), (24, 26, 33), 3, grain=0.5)
        d = ImageDraw.Draw(im)
        wc, lw = (92, 100, 122, 255), int(2.2 * sc)
        for y in range(rows):
            for x in range(cols):
                if x + 1 < cols and frozenset(((x, y), (x + 1, y))) not in opened:
                    d.line([((x + 1) * cs * sc, y * cs * sc), ((x + 1) * cs * sc, (y + 1) * cs * sc)], fill=wc, width=lw)
                if y + 1 < rows and frozenset(((x, y), (x, y + 1))) not in opened:
                    d.line([(x * cs * sc, (y + 1) * cs * sc), ((x + 1) * cs * sc, (y + 1) * cs * sc)], fill=wc, width=lw)
        d.rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], outline=wc, width=lw * 2)
        s.bake(-1, with_shadow(from_pil(im, sc, 0, 0), 14, 0.6), ox, oy, 0)
        ctr = lambda c: (ox + (c[0] + 0.5) * cs, oy + (c[1] + 0.5) * cs)
        st = (0, rows // 2)
        s.c0 = ctr(st)
        c1 = s.cap('c1', 'Until eight weeks ago, the polite consensus in tech was that AI would sweep verifiable grunt work')
        c2 = s.cap('c2', 'while humans kept a monopoly on taste:')
        c3 = s.cap('c3', 'the search compass that tells a great mathematician, drug hunter, or kernel engineer')
        c4 = s.cap('c4', 'which three paths in an infinite dark room are worth checking.')
        c5 = s.cap('c5', 'You have to smell where the bridge lives.')
        c6 = s.cap('c6', 'October and November put that to bed.', lead=0.5)
        c7 = s.cap('c7', 'Freed from having to fit an argument inside human working memory, its compass cuts straight through solid rock.')
        s.hold('end', 1.8)
        s.paths = []
        for j, (tgt, t0) in enumerate((((31, 1), c3 + 0.4), ((30, 13), c4 + 0.1), ((31, 7), c4 + 2.0))):
            pts = np.array([ctr(c) for c in maze_path(opened, st, tgt)], float)
            n = len(pts)
            fine = np.stack([np.interp(np.linspace(0, n - 1, n * 5), np.arange(n), pts[:, k]) for k in (0, 1)], 1)
            sk = Stroke([wobble(fine, 3.0, j)], (236, 228, 206), 5)
            dur = 2.6 + n * 0.012
            s.stroke(t0, dur, sk, tool='pencil', vol=0.8)
            s.paths.append((t0, t0 + dur, sk))
        s.ta = c7 + 2.6
        ex = ox + 1600 + 40
        s.alien = Stroke([np.array([[s.c0[0], s.c0[1]], [ex, s.c0[1]]], float)], GRN, 7)
        s.stroke(s.ta, 0.42, s.alien, tool=None, ease=acc, snd=False)
        s.snd(s.ta, 'whoosh', dur=0.42)
        s.stamp(s.ta + 0.62, P.stamp_mark('VERIFIED', (70, 230, 150), 40, s=1.5, seed=8), ex - 250, s.c0[1] - 78, -5, shake=8)
        # compass
        cim = Image.new('RGBA', (360, 360), (0, 0, 0, 0))

        def cz(dd, k):
            for rr, col in ((176, (120, 92, 44)), (166, (206, 168, 84)), (140, (238, 232, 214)), (136, (226, 219, 198))):
                dd.ellipse([180 * k - rr * k, 180 * k - rr * k, 180 * k + rr * k, 180 * k + rr * k], fill=col + (255,))
            for i in range(24):
                a = i * math.pi / 12
                r0 = 104 if i % 6 == 0 else 120
                dd.line([(180 * k + math.cos(a) * r0 * k, 180 * k + math.sin(a) * r0 * k), (180 * k + math.cos(a) * 132 * k, 180 * k + math.sin(a) * 132 * k)], fill=(70, 62, 50, 255), width=3 * k)
        P.aa(cim, cz, 2)
        s.comp = with_shadow(from_pil(cim, 2.0), 12, 0.6)
        ndl = Image.new('RGBA', (300, 60), (0, 0, 0, 0))

        def nz(dd, k):
            dd.polygon([(150 * k, 12 * k), (292 * k, 30 * k), (150 * k, 48 * k)], fill=(204, 44, 36, 255))
            dd.polygon([(150 * k, 12 * k), (8 * k, 30 * k), (150 * k, 48 * k)], fill=(84, 88, 98, 255))
            dd.ellipse([138 * k, 18 * k, 162 * k, 42 * k], fill=(40, 40, 46, 255))
        P.aa(ndl, nz, 2)
        s.ndl = from_pil(ndl, 2.0)
        s.live.append(s.compass)
        s.key(0, -50, 20, 0.97)
        s.key(c6, -45, 24, 1.01)
        s.key(s.dur, -40, 26, 1.04)

    def needle(s, t):
        ang = -90 + 60 * math.sin(t * 1.3) * (1 - seg(t, s.paths[0][0] - 1.5, s.paths[0][0]))
        for (t0, t1, sk) in s.paths:
            if t >= t0 - 0.4:
                tip = sk.tip(seg(t, t0, t1))
                a = math.degrees(math.atan2(tip[1] - s.c0[1], tip[0] - s.c0[0] + 60))
                ang = lerp(ang, a, ss(seg(t, t0 - 0.4, t0 + 0.2)))
        k = seg(t, s.ta - 0.9, s.ta - 0.5)
        ang = lerp(ang, 0, back(k)) if k > 0 else ang
        return ang + (1 - min(1, k)) * 2.5 * math.sin(t * 7)

    def compass(s, fr, C, t):
        x, y = s.c0[0] - 105, s.c0[1]
        place(fr, C, s.comp, x, y)
        place(fr, C, s.ndl, x, y, s.needle(t), sh=False)

    def lamp_gain(s, t):
        return 0.82


class S07(Base):
    name, slug, fin, fout = 's07', 'THE BOTTLENECK', 0.5, 0.5
    rect = (-1750, -800, 1300, 800)

    def build(s):
        im, _ = P.lined_pad(620, 800, 1.0, seed=6)
        pad = with_shadow(from_pil(im, 1.0, 0, 0), 12, 0.5)
        PO = (120, -560, 3)
        s.bake(-1, pad, *PO)
        Lp = lambda lx, ly: loc(PO[0], PO[1], PO[2], lx, ly)
        c1 = s.cap('c1', 'Maynard put his finger directly on what binds next, estimating he\'ll need a year or two alone with pen and paper to digest Riemann:')
        c2 = s.cap('c2', '*"Now the key bottleneck is in human understanding.*')
        c3 = s.cap('c3', "*Just as if there's a message from aliens from outer space saying,*")
        c4 = s.cap('c4', "*'Oh, we've got a proof of the Riemann hypothesis, we're not going to tell you anything about it,*")
        c5 = s.cap('c5', "*but here's a zero-knowledge proof that it's definitely correct'*")
        c6 = s.cap('c6', '*this would be completely unsatisfying and it wouldn\'t really change anything for me."*')
        c8 = s.cap('c8', 'An alien zero-knowledge certificate changes nothing for an Oxford mathematician until he understands why it holds.', lead=0.5)
        c9 = s.cap('c9', 'But a semi-conductor team, a short-seller, or an ICU neurologist trying to save a dying patient before Friday')
        c10 = s.cap('c10', 'will deploy a verified alien answer before lunch')
        c11 = s.cap('c11', 'and let academics reverse-engineer it in 2029.')
        s.hold('end', 1.6)
        s.c8 = c8
        x, y = Lp(96, 84)
        s.write(c1 + 3.2, 1.7, HandText('Why does it work?', 'hand_b', 66, PENC), x, y, PO[2] - 1)
        s.mv(P.box_sealed(1.5), c3 + 0.3, 0.9, (-1700, -40, -14), (-520, -130, -3), snd='slide')
        s.stamp(c5 + 2.2, P.stamp_mark('VERIFIED', (40, 200, 130), 34, s=1.5, seed=4), -372, -236, -7)
        x, y = Lp(96, 168)
        s.write(c6 + 0.6, 1.2, HandText('Step 1.', 'hand', 56, PENC), x, y, PO[2] - 1)
        ys = [262, 300, 338, 376, 414, 452]
        for i, ly in enumerate(ys):
            t0 = c6 + 2.4 + i * 3.1
            w = 430 - (150 if i == 2 else 0)
            pts = p_line(96, ly, 96 + w, ly + 2, n=90, amp=0, seed=i)
            pts[:, 1] += 7 * np.sin(np.linspace(0, w / 9.0, 90) + i) * (0.6 + 0.4 * np.sin(np.linspace(0, 9, 90) * (i + 1)))
            pts = np.array([Lp(px, py) for px, py in pts])
            s.stroke(t0, 2.7, Stroke([pts], PENC, 3.2), tool='pencil', vol=0.55)
        tk = [P.ticket('SEMI-CONDUCTOR TEAM', w=620, s=1.5, seed=1), P.ticket('SHORT-SELLER', w=620, s=1.5, seed=2),
              P.ticket('ICU NEUROLOGIST', 'A DYING PATIENT. FRIDAY.', w=620, s=1.5, seed=3)]
        dep = P.stamp_mark('DEPLOYED', P.GREEN, 34, check=False, s=1.5, seed=6)
        for i, tkt in enumerate(tk):
            x, y, r = -1135, -300 + i * 150, (-3, 2, -2)[i]
            s.mv(tkt, c9 + (0.5, 1.6, 2.6)[i], 0.28, (x - 60, y - 50, r + 8, 1.5), (x, y, r), ease=acc, snd='slap')
            s.stamp(c10 + 0.5 + i * 0.42, dep, x + 196, y + 4, (-9, -5, -11)[i], shake=5)
        x, y = Lp(430, 560)
        s.mv(P.sticky('see you\nin 2029', 1.5, 230, 190, size=54), c11 + 0.8, 0.28, (x + 40, y - 60, 14, 1.5), (x, y, 6), ease=acc, snd='slap')
        s.key(0, 430, -170, 1.02)
        s.key(c3, 430, -170, 1.05)
        s.key(c3 + 1.6, -60, -110, 0.9)
        s.key(c6, -60, -110, 0.92)
        s.key(c8, 300, -160, 1.0)
        s.key(c9 - 0.2, 320, -160, 1.02)
        s.key(c9 + 1.2, -170, -70, 0.74)
        s.key(s.dur, -170, -70, 0.77)

    def tod_at(s, t):
        return lerp(0.0, 0.3, seg(t, s.c8, s.dur))


SCENES_A = [S01, S02, S03, S04, S05, S06, S07]
