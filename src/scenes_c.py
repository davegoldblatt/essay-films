"""The predictions act: six domino chains. Each chain is a hero call with a worked vignette, then one mid-size
domino per further prediction with an evidence card and 'then' slips. Text lives in chains_data.py."""
from lib import *
from scenes_a import PENC, GRN, acc
from scenes_b import Late, BL
from chains_data import CHAINS

K = 2.8
INK = (34, 34, 40)


def card(w, h, tint=(236, 230, 212), seed=0):
    im, d = P.sheet(w, h, K, seed=seed, tint=tint)
    return im, d


def fin(im, sh=True):
    im = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
    sp = from_pil(im, K / 2)
    return with_shadow(sp, 8, 0.5) if sh else sp


def tx(im, s, x, y, key='mono_b', size=17, col=(70, 70, 80), anchor='tl', track=1.0, maxw=None):
    P.paste(im, text(s, key, size, col, s=K, anchor=anchor, track=track, maxw=maxw), x * K, y * K)


def ln(d, pts, col=INK, w=2.0):
    d.line([(x * K, y * K) for x, y in pts], fill=col + (255,) if len(col) == 3 else col, width=max(1, int(w * K)), joint='curve')


def box(d, x0, y0, x1, y1, fill=None, out=None, w=2.0):
    d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=fill, outline=out, width=max(1, int(w * K)))


def dot(d, x, y, r, fill):
    d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=fill)


def slip(txt, w=660, s=1.4):
    t = text(txt, 'type', 29, (30, 30, 36), maxw=w - 70, lead=1.28, s=s)
    h = int(50 + len(t.lines) * 37 + 16)
    im, d = P.sheet(w, h, s, seed=crc(txt) % 97, tint=(238, 230, 206))
    d.rectangle([0, 0, 10 * s, h * s], fill=(198, 44, 34, 255))
    P.paste(im, text('THEN', 'mono_b', 15, P.RED, s=s, track=2), 30 * s, 10 * s)
    P.paste(im, t, 30 * s, 34 * s)
    return with_shadow(from_pil(im, s), 8, 0.5), h


# ---------------------------------------------------------------- evidence cards for the smaller dominoes
def ecard(name):
    r = np.random.default_rng(crc(name))
    W_, H_ = 660, 270
    dark = name == 'plate'
    im, d = card(W_, H_, (22, 24, 32) if dark else (206, 180, 142) if name == 'glyphs' else (236, 230, 212), crc(name) % 50)
    lab = lambda s, col=(90, 90, 100): tx(im, s, 22, 16, col=(170, 176, 196) if dark else col)
    if name == 'glyphs':
        lab('LINEAR A  /  ROUGHLY 1,400 TABLETS', (90, 66, 40))
        for row in range(3):
            for c in range(13):
                x, y = 40 + c * 46, 66 + row * 64
                for _ in range(int(r.integers(3, 6))):
                    a, b = r.uniform(0, 30, 2), r.uniform(0, 44, 2)
                    ln(d, [(x + a[0], y + b[0]), (x + a[1], y + b[1])], (60, 40, 26), 2.2)
    elif name == 'audit':
        lab('THREE "INDEPENDENT" TELESCOPE STACKS')
        for c in range(3):
            x = 24 + c * 212
            box(d, x, 50, x + 196, 250, fill=(246, 244, 236, 255), out=(120, 120, 130, 255), w=1)
            tx(im, 'STACK ' + 'ABC'[c], x + 10, 56, size=13)
            for i in range(9):
                y = 84 + i * 18
                if i == 5:
                    box(d, x + 8, y - 4, x + 188, y + 10, fill=(214, 60, 44, 90), out=(198, 44, 34, 255), w=1.2)
                box(d, x + 14 + (i % 3) * 10, y, x + 14 + (i % 3) * 10 + (150 if i == 5 else r.uniform(60, 150)), y + 6, fill=(70, 80, 100, 255))
    elif name == 'plate':
        lab('ARCHIVAL SKY PLATE  /  THROWN AWAY AS NOISE')
        for _ in range(170):
            x, y, b = r.uniform(10, 650), r.uniform(46, 262), r.uniform(0.3, 1)
            dot(d, x, y, 0.8 + b * 1.6, (int(200 * b) + 40,) * 3 + (255,))
        for i in range(6):
            dot(d, 392 + i * 15, 168 - i * 7, 2.6, (110, 114, 130, 255))
        d.ellipse([360 * K, 100 * K, 500 * K, 200 * K], outline=(214, 60, 44, 255), width=int(3 * K))
    elif name == 'hist':
        lab('SLEEP-AND-COMMIT GAPS BY HOUR, 1995 TO 2011')
        ln(d, [(30, 236), (636, 236)], (60, 60, 70), 1.5)
        for i in range(24):
            hgt = 12 + 130 * max(0.0, math.sin((i - 9) / 24 * 2 * math.pi) * 0.5 + 0.5) ** 1.6 * r.uniform(0.8, 1.1)
            hgt = 5 if 3 <= i <= 8 else hgt
            x = 34 + i * 25
            box(d, x, 236 - hgt, x + 18, 236, fill=(110, 118, 140, 255))
            box(d, x - 2, 236 - hgt * r.uniform(0.92, 1.06) - 2, x + 20, 236, out=(198, 44, 34, 255), w=1.4)
        tx(im, 'BITCOIN v0.1.0', 420, 52, size=15)
        tx(im, 'ONE ARCHIVED POSTER', 420, 74, size=15, col=P.RED)
    elif name == 'primes':
        lab('THE GAP BETWEEN PRIMES')
        ln(d, [(30, 190), (630, 190)], (60, 60, 70), 1.5)
        for i, p in enumerate([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59]):
            dot(d, 34 + p * 10, 190, 5, (34, 34, 40, 255))
        d.arc([60 * K, 80 * K, 560 * K, 300 * K], 180, 360, fill=(140, 140, 150, 255), width=int(2 * K))
        tx(im, '246', 290, 86, 'disp', 34, (140, 140, 150), 'tc')
        ln(d, [(262, 96), (322, 118)], P.RED, 3)
        d.arc([444 * K, 170 * K, 464 * K, 210 * K], 180, 360, fill=P.RED + (255,), width=int(3 * K))
        tx(im, '2', 454, 122, 'disp', 40, P.RED, 'tc')
    elif name == 'fork':
        lab('LAYER-2 ROLLUP, ONE WEEKEND')
        for i in range(5):
            x = 40 + i * 84
            box(d, x, 120, x + 56, 176, fill=(246, 244, 236, 255), out=INK + (255,), w=2)
            if i:
                ln(d, [(x - 28, 148), (x, 148)], INK, 2)
        for dy, col in ((-58, GRN), (58, (150, 150, 160))):
            ln(d, [(432, 148), (470, 148 + dy), (498, 148 + dy)], col, 2.4)
            for i in range(2):
                box(d, 498 + i * 78, 120 + dy, 554 + i * 78, 176 + dy, fill=(246, 244, 236, 255), out=col + (255,), w=2.4)
        tx(im, 'HARD FORK', 440, 228, 'disp', 26, P.RED)
    elif name == 'one':
        lab('RX  /  DESIGNED AFTER THE DAY OF SEQUENCING')
        tx(im, 'PATIENT POPULATION', 40, 76, 'type', 28, INK)
        tx(im, '1', 520, 40, 'disp', 150, P.RED)
        tx(im, '45 DAYS      $30,000', 40, 150, 'mono_b', 30, INK)
        ln(d, [(40, 206), (440, 206)], (120, 120, 130), 1.2)
    elif name == 'venom':
        lab('ONE JAB, KEPT IN A WARM DRAWER')
        for i, nm in enumerate(('COBRA', 'MAMBA', 'KRAIT', 'VIPER')):
            x = 26 + i * 158
            box(d, x, 60, x + 136, 110, fill=(246, 244, 236, 255), out=INK + (255,), w=1.6)
            tx(im, nm, x + 68, 70, 'type', 24, INK, 'tc')
            ln(d, [(x + 68, 110), (330, 190)], (120, 120, 130), 1.4)
        d.rounded_rectangle([250 * K, 190 * K, 410 * K, 246 * K], radius=12 * K, fill=(40, 150, 100, 255))
        tx(im, 'UNIVERSAL', 330, 204, 'mono_b', 19, (240, 250, 244), 'tc')
    elif name == 'fly':
        lab('~140,000 NEURONS, EVERY WEIGHT INFERRED')
        pts = [(330 + 250 * math.sqrt(r.random()) * math.cos(a), 156 + 84 * math.sqrt(r.random()) * math.sin(a)) for a in r.uniform(0, 6.28, 90)]
        for _ in range(150):
            a, b = pts[int(r.integers(90))], pts[int(r.integers(90))]
            if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 150:
                ln(d, [a, b], (120, 126, 150, 150), 0.8)
        for i, p in enumerate(pts):
            dot(d, p[0], p[1], 3.4, GRN + (255,) if i % 5 == 0 else (60, 64, 80, 255))
    elif name == 'magnet':
        lab('TWO OF THE CHEAPEST ELEMENTS ON EARTH')
        for i, (sy, z, col) in enumerate((('Fe', '26', INK), ('N', '7', INK), ('Nd', '60', (150, 150, 160)))):
            x = 60 + i * 150 + (120 if i == 2 else 0)
            box(d, x, 70, x + 120, 220, fill=(246, 244, 236, 255), out=col + (255,), w=2.4)
            tx(im, sy, x + 60, 100, 'disp', 64, col, 'tc')
            tx(im, z, x + 12, 76, size=18, col=col)
        tx(im, '>', 372, 106, 'disp', 64, INK)
        ln(d, [(470, 60), (610, 230)], P.RED, 4)
    elif name == 'torus':
        lab('SAME MACHINE, NEW COIL LAW')
        for rr, col, wv in ((112, (150, 150, 160), 9.0), (112, GRN, 0.0)):
            pts = [(190 + (0 if wv else 280) + (rr + wv * math.sin(a * 7) + wv * 0.6 * math.sin(a * 13 + 1)) * math.cos(a) * 1.25,
                    156 + (rr + wv * math.sin(a * 7)) * math.sin(a) * 0.72) for a in np.linspace(0, 6.3, 120)]
            ln(d, pts, col, 3)
            cx = 190 + (0 if wv else 280)
            d.ellipse([(cx - 60) * K, (156 - 34) * K, (cx + 60) * K, (156 + 34) * K], outline=(60, 60, 70, 255), width=int(1.5 * K))
        tx(im, 'x2', 330, 128, 'disp', 44, GRN, 'tc')
    elif name == 'cad':
        lab('GEOMETRIC KERNEL  /  LICENSE: $0')
        o, a, b, c = (250, 200), (150, -50), (-110, -40), (0, -110)
        P3 = lambda i, j, k: (o[0] + a[0] * i + b[0] * j + c[0] * k + 80, o[1] + a[1] * i + b[1] * j + c[1] * k + 30)
        for e in (((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, 0), (0, 0, 1)), ((1, 0, 0), (1, 1, 0)), ((0, 1, 0), (1, 1, 0)), ((1, 0, 0), (1, 0, 1)),
                  ((0, 1, 0), (0, 1, 1)), ((0, 0, 1), (1, 0, 1)), ((0, 0, 1), (0, 1, 1)), ((1, 1, 0), (1, 1, 1)), ((1, 0, 1), (1, 1, 1)), ((0, 1, 1), (1, 1, 1))):
            ln(d, [P3(*e[0]), P3(*e[1])], (40, 70, 130), 2)
        d.ellipse([318 * K, 62 * K, 398 * K, 96 * K], outline=(40, 70, 130, 255), width=int(2 * K))
    elif name == 'key':
        lab('TEN MILLION FUZZER RUNS WALKED PAST IT')
        d.ellipse([60 * K, 100 * K, 170 * K, 210 * K], outline=(120, 96, 40, 255), width=int(14 * K))
        box(d, 166, 146, 520, 164, fill=(120, 96, 40, 255))
        for x, hh in ((440, 40), (476, 56), (506, 34)):
            box(d, x, 164, x + 16, 164 + hh, fill=(120, 96, 40, 255))
        for i in range(15):
            dot(d, 190 + i * 28, 236, 6, P.RED + (255,) if i == 14 else (90, 90, 100, 255))
    elif name == 'tree':
        lab('PUBLIC RECORDS, NINE JURISDICTIONS')
        lv = [[330], [170, 490], [90, 250, 410, 570], [50, 130, 210, 290, 370, 450, 530, 610]]
        for i, row in enumerate(lv):
            for j, x in enumerate(row):
                y = 62 + i * 56
                if i:
                    ln(d, [(x, y), (lv[i - 1][j // 2], y - 40)], (120, 120, 130), 1.4)
                box(d, x - 24, y, x + 24, y + 22, fill=(246, 244, 236, 255), out=INK + (255,), w=1.4)
        d.ellipse([340 * K, 216 * K, 400 * K, 266 * K], outline=P.RED + (255,), width=int(3.4 * K))
    elif name == 'wire':
        lab('WIRE TRANSFER  /  LIMIT OVERRIDE')
        tx(im, '$100,000,000', 36, 60, 'disp', 64, INK)
        tx(im, 'AUTHORIZED BY VOICE:  CFO', 36, 156, 'type', 24, INK)
        ln(d, [(36 + i * 6, 222 + 22 * math.sin(i * 0.9) * math.sin(i * 0.13) ** 2) for i in range(100)], (40, 70, 130), 1.8)
    elif name == 'org':
        lab('ORG CHART')
        box(d, 250, 54, 410, 116, fill=(246, 244, 236, 255), out=INK + (255,), w=2)
        tx(im, 'CEO', 330, 58, 'type', 26, INK, 'tc')
        tx(im, '0 6 * * *', 330, 90, 'mono_b', 15, P.RED, 'tc')
        for i in range(5):
            x = 30 + i * 126
            ln(d, [(330, 116), (x + 48, 180)], (120, 120, 130), 1.4)
            box(d, x, 180, x + 96, 232, fill=(246, 244, 236, 255), out=INK + (255,), w=1.6)
            tx(im, 'HUMAN', x + 48, 194, size=14, col=INK, anchor='tc')
    return fin(im)


# ---------------------------------------------------------------- hero vignettes
def slap(s, sp, t, x, y, rot=0, snd='slap'):
    s.mv(sp, t, 0.26, (x + 24, y - 44, rot + 6, 1.4), (x, y, rot), ease=acc, snd=snd)


def mark(s, t, x, y, rx, ry, dur=0.7, tool='marker', col=None, w=9):
    s.stroke(t, dur, Stroke([p_ellipse(x, y, rx, ry, amp=4, seed=int(x + y) % 97)], col or P.RED, w), tool=tool)


def v_agade(s, ox, oy, c):
    im, d = card(1000, 640, (212, 203, 172), 3)
    r = np.random.default_rng(5)
    for off, wv in ((0, 60), (150, 40)):
        ln(d, [(x, 250 + off + wv * math.sin(x / 150.0 + off) + 60 * math.sin(x / 420.0)) for x in range(0, 1001, 20)], (86, 130, 170), 7)
    for _ in range(60):
        x, y = r.uniform(20, 980), r.uniform(20, 620)
        ln(d, [(x, y), (x + 14, y + r.uniform(-3, 3))], (170, 160, 130), 1.2)
    dot(d, 300, 430, 9, INK + (255,))
    tx(im, 'KISH', 316, 416, 'type', 26, INK)
    tx(im, 'IRAQI FLOODPLAIN', 30, 22, size=20)
    s.mv(fin(im), c[0] + 0.4, 0.8, (ox - 900, oy + 300, -12), (ox + 500, oy + 330, -1.5), snd='slide')
    slap(s, P.ticket('ALREADY SCANNED', 'SITTING ON UNIVERSITY SERVERS', w=520, s=1.5, seed=2), c[1] + 0.4, ox + 330, oy + 760, 2)
    for j, (qx, qy) in enumerate(((420, 150), (700, 520), (880, 170))):
        s.write(c[3] + 0.5 + j * 0.9, 0.3, HandText('?', 'hand_b', 90, PENC), ox + qx, oy + qy, -6 + j * 5)
    slap(s, P.ticket('$5,000 OF COMPUTE', 'A MULTI-WEEK AGENT HARNESS', w=520, s=1.5, seed=3), c[4] + 1.0, ox + 780, oy + 780, -2)
    for i in range(3):
        tb, td = card(150, 104, (176, 140, 98), 7 + i)
        for y in range(18, 96, 14):
            for x in range(14, 138, 10):
                ln(td, [(x, y), (x + r.uniform(2, 7), y + r.uniform(-5, 5))], (80, 56, 34), 1.6)
        slap(s, fin(tb), c[2] + 0.4 + i * 0.7, ox + 90 + i * 14, oy + 120 + i * 150, (-8, 5, -4)[i])
    kx, ky = ox + 300, oy + 440
    s.stroke(c[5] + 0.8, 1.6, Stroke([p_ellipse(kx, ky, 330, 300, amp=5, seed=2, turns=0.55, start=-1.9)], PENC, 4), tool='pencil')
    sim, sd = card(330, 560, (38, 42, 46), 9)
    for _ in range(40):
        x, y = r.uniform(10, 320), r.uniform(10, 550)
        box(sd, x, y, x + r.uniform(10, 50), y + r.uniform(4, 30), out=(70, 76, 82, 255), w=0.8)
    box(sd, 120, 150, 250, 250, out=(150, 160, 170, 255), w=1.6)
    box(sd, 150, 176, 210, 226, out=(150, 160, 170, 255), w=1.2)
    tx(sim, 'CORONA, 1960s', 14, 12, size=16, col=(170, 176, 190))
    s.mv(fin(sim), c[6] + 0.3, 0.7, (ox + 1500, oy + 200, 10), (ox + 800, oy + 340, 2), snd='slide')
    px, py = ox + 820, oy + 262
    s.stroke(c[7] + 0.5, 0.5, Stroke([p_line(px - 34, py - 34, px + 34, py + 34, n=10, amp=1), p_line(px + 34, py - 34, px - 34, py + 34, n=10, amp=1)], P.RED, 10), tool='marker')
    mark(s, c[7] + 1.2, px, py, 96, 84)
    s.write(c[7] + 2.2, 0.6, HandText('AGADE', 'marker', 58, P.RED), px - 110, py + 100, -4, tool='marker')
    s.stroke(c[8] + 0.6, 1.6, Stroke([p_poly([(px - 60, py - 52), (px + 62, py - 50), (px + 60, py + 50), (px - 62, py + 52), (px - 60, py - 52)], 10, 1.5, 3)], PENC, 4), tool='pencil')


def v_pnp(s, ox, oy, c):
    tl = P.fanfold(1.0, seed=4)
    pr = with_shadow(Sprite(tl.a[:430], 0, 0, 1.0), 10, 0.5)
    s.bake(-1, pr, ox + 20, oy + 40, -2)
    slap(s, P.ticket('30,000,000 LINES', 'THE "ALIEN INVARIANT"', w=520, s=1.5, seed=3), c[0] + 0.6, ox + 400, oy + 560, 2)
    s.stamp(c[4] + 3.4, P.stamp_mark('VERIFIED', P.GREEN, 70, s=1.5, seed=6), ox + 400, oy + 250, -8, shake=9)
    slap(s, P.ticket('REFEREE TIME: 24 HOURS', 'WAS: THREE YEARS OF PEER REVIEW', w=560, s=1.5, seed=4), c[4] + 4.4, ox + 400, oy + 700, -1.5)
    im, _ = P.lined_pad(370, 500, 1.0, seed=9)
    s.bake(-1, with_shadow(from_pil(im, 1.0, 0, 0), 10, 0.5), ox + 770, oy + 20, 3)
    x, y = loc(ox + 770, oy + 20, 3, 80, 70)
    s.write(c[2] + 0.6, 1.6, HandText('In plain English:', 'hand_b', 40, PENC), x, y, 2)
    ck, d = card(520, 210, (226, 236, 226), 12)
    tx(ck, 'CLAY MATHEMATICS INSTITUTE', 24, 18, size=18, col=(40, 80, 60))
    tx(ck, 'PAY TO:', 24, 76, 'type', 26, INK)
    ln(d, [(150, 108), (490, 108)], (60, 60, 70), 1.4)
    tx(ck, '$1,000,000', 24, 130, 'disp', 50, INK)
    cx, cy = ox + 1050, oy + 690
    slap(s, fin(ck), c[8] + 0.5, cx, cy, -3)
    s.write(c[8] + 2.8, 0.4, HandText('?', 'marker', 90, P.RED), cx + 20, cy - 90, -6, tool='marker')


def v_ffi(s, ox, oy, c):
    im, d = card(1000, 430, (234, 236, 228), 4)
    tx(im, 'DEEP SLEEP, NIGHT BY NIGHT', 30, 20, size=20)
    ln(d, [(60, 360), (960, 360)], (60, 60, 70), 1.6)
    for i in range(7):
        x = 60 + i * 150
        ln(d, [(x, 360), (x, 372)], (60, 60, 70), 1.6)
        tx(im, 'DAY %d' % (i * 10), x, 378, size=15, anchor='tc')
    O = (ox, oy + 30, -1)
    s.bake(-1, fin(im), ox + 500, oy + 245, -1)
    Lc = lambda x, y: loc(ox + 500, oy + 245, -1, x - 500, y - 215)
    flat = np.array([Lc(60 + u * 430, 330 + 5 * math.sin(u * 60) + 3 * math.sin(u * 23)) for u in np.linspace(0, 1, 90)])
    s.stroke(c[0] + 1.2, 3.2, Stroke([flat], PENC, 3.4), tool='pencil', vol=0.6)
    slap(s, P.ticket('$2,000,000 AND 18 MONTHS', 'HUNDREDS OF CANDIDATES, DISHES, RODENTS', w=640, s=1.5, seed=5), c[1] + 0.6, ox + 360, oy + 560, -2)
    s.write(c[2] + 0.5, 3.4, HandText('x  x  x  x  x  x  x  x  x  x  x', 'hand_b', 56, PENC), ox + 60, oy + 650, -1)
    s.stroke(c[5] + 0.8, 0.4, Stroke([p_line(ox + 70, oy + 548, ox + 640, oy + 560, amp=3, seed=1)], P.RED, 9), tool='marker')
    s.write(c[5] + 1.4, 0.7, HandText('2 WEEKS', 'marker', 70, P.RED), ox + 700, oy + 512, -4, tool='marker')
    wave = np.array([Lc(500 + u * 440, 330 - 110 * (0.5 - 0.5 * math.cos(u * 6.28 * 4.5)) * min(1, u * 5)) for u in np.linspace(0, 1, 140)])
    s.stroke(c[6] + 0.4, 4.2, Stroke([wave], PENC, 3.8), tool='pencil', vol=0.7)
    x, y = Lc(940, 250)
    mark(s, c[8] + 0.4, x - 10, y + 130, 70, 44)


def v_lk99(s, ox, oy, c):
    im = Image.new('RGBA', (int(460 * K), int(340 * K)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im, 'RGBA')
    r = np.random.default_rng(3)
    for _ in range(26):
        x, y, rr = r.uniform(40, 420), r.uniform(40, 300), r.uniform(30, 70)
        dot(d, x, y, rr, (236, 242, 250, 26))
    d.rounded_rectangle([70 * K, 60 * K, 390 * K, 280 * K], radius=18 * K, fill=(228, 236, 246, 255), outline=(180, 196, 214, 255), width=int(2 * K))
    for _ in range(14):
        x, y = r.uniform(90, 370), r.uniform(80, 260)
        ln(d, [(x, y), (x + r.uniform(8, 30), y + r.uniform(-4, 4))], (200, 212, 226), 1.2)
    ice = fin(im.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(1.2)))
    bx, by = ox + 280, oy + 250
    s.bake(-1, ice, bx, by, -3)
    s.bake(-1, P.ticket('DRY ICE, ~195 K', 'HARDWARE STORE', w=420, s=1.5, seed=7), bx, by + 250, 2)
    pim = Image.new('RGBA', (int(120 * K), int(120 * K)), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pim, 'RGBA')
    dot(pd, 60, 60, 50, (40, 42, 50, 255))
    dot(pd, 60, 60, 40, (58, 60, 70, 255))
    dot(pd, 46, 44, 12, (110, 114, 126, 200))
    pel = with_shadow(fin(pim, sh=False), 9, 0.6)
    t_up = c[5] + 1.0

    def pellet(fr, C, t):
        e = eio(seg(t, t_up, t_up + 1.6))
        bob = e * 3 * math.sin(t * 2.3)
        place(fr, C, pel, bx + bob, by - 8 * e, t * 14 * e, 1 + 0.12 * e, shoff=(5 + 30 * e, 7 + 40 * e), shop=1 - 0.4 * e)
    s.live.append(pellet)
    s.snd(t_up, 'whoosh', dur=1.2, vol=0.6)
    rc, rd = card(520, 300, (236, 232, 216), 8)
    tx(rc, 'QUENCH RECIPE, SECOND BY SECOND', 22, 16, size=17)
    ln(rd, [(40, 250), (490, 250)], (60, 60, 70), 1.4)
    ln(rd, [(40, 60), (40, 250)], (60, 60, 70), 1.4)
    rx, ry = ox + 800, oy + 190
    slap(s, fin(rc), c[3] + 0.4, rx, ry, 2)
    zz = [(0, 180), (60, 30), (110, 30), (130, 150), (190, 150), (210, 60), (260, 60), (280, 170), (340, 100), (360, 176), (430, 176)]
    s.stroke(c[4] + 0.6, 4.0, Stroke([np.array([(rx - 215 + x, ry - 90 + y) for x, y in zz], float)], GRN, 5), tool=None, snd=False)
    rep = P.stamp_mark('REPLICATED', P.GREEN, 26, check=False, s=1.5, seed=2)
    for i, nm in enumerate(('MIT', 'TOKYO', 'ETH ZURICH')):
        x, y = ox + 800, oy + 440 + i * 128
        slap(s, P.ticket(nm, 'LIVESTREAM', w=500, s=1.5, seed=20 + i), c[0] + 0.6 + i * 0.5, x, y, (-2, 1.5, -1)[i])
        s.stamp(c[6] + 0.6 + i * 0.5, rep, x + 130, y, -7 + i * 4, shake=5)


def v_cuda(s, ox, oy, c):
    for i, nm in enumerate(('NCCL', 'cuDNN', 'CUDA')):
        s.bake(-1, P.card('', nm, 'C++ and assembly edge cases', seed=30 + i, w=320, h=190), ox + 200 + i * 22, oy + 130 + i * 30, (-4, 3, -1)[i])
    slap(s, P.ticket('18 YEARS, 30,000,000 LINES', w=600, s=1.5, seed=8), c[1] + 0.5, ox + 330, oy + 380, 2)
    slap(s, P.ticket('4,000 ENGINEERS', '8 FIGURE COMP PACKAGES', w=520, s=1.5, seed=9), c[2] + 0.4, ox + 300, oy + 520, -2)
    mg = Image.new('RGBA', (int(360 * K), int(130 * K)), (0, 0, 0, 0))
    md = ImageDraw.Draw(mg, 'RGBA')
    for i in range(3):
        x = 60 + i * 120
        dot(md, x, 64, 50, (232, 228, 218, 255))
        dot(md, x, 64, 40, (70, 44, 26, 255))
        box(md, x + 44, 54, x + 68, 74, fill=(232, 228, 218, 255))
    s.bake(-1, with_shadow(fin(mg, sh=False), 8, 0.5), ox + 300, oy + 700, 3)
    gx, gy, t0, t1 = ox + 640, oy + 60, c[3] + 0.8, c[4] + 6.0
    s.bake(-1, P.ticket('BOUNDED KERNEL JOBS', 'GRADED BY HARDWARE TIMERS', w=440, s=1.5, seed=11), gx + 190, gy + 400, -1)
    order = np.random.default_rng(4).permutation(96)
    s.snd(t0, 'printer', dur=t1 - t0, vol=0.5)

    def grid(fr, C, t):
        if t < t0 - 0.3:
            return
        z = zoom_of(C)
        nd = int(96 * seg(t, t0, t1))
        for k in range(96):
            x, y = gx + (k % 12) * 34, gy + (k // 12) * 34
            p0, p1 = xf(C, x, y), xf(C, x + 28, y + 28)
            done = np.where(order == k)[0][0] < nd
            cv2.rectangle(fr, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), (40, 170, 110) if done else (222, 216, 200), -1, cv2.LINE_AA)
    s.live.append(grid)
    sc, sd = card(420, 250, (236, 232, 216), 14)
    tx(sc, 'MARKET CAP, ONE WEEK', 20, 14, size=17)
    ln(sd, [(30, 220), (400, 220)], (60, 60, 70), 1.4)
    sx, sy = ox + 850, oy + 660
    slap(s, fin(sc), c[8] + 0.3, sx, sy, -2)
    s.stroke(c[8] + 1.0, 0.9, Stroke([np.array([(sx - 170 + x, sy - 60 + y) for x, y in ((0, 0), (60, 8), (110, -6), (150, 30), (200, 90), (250, 110), (330, 150))], float)], P.RED, 8), tool='marker')
    s.write(c[8] + 2.2, 0.6, HandText('-$300B', 'marker', 64, P.RED), sx - 30, sy - 120, -5, tool='marker')


def v_short(s, ox, oy, c):
    cr, d = card(620, 150, (24, 28, 26), 3)
    tx(cr, '0 3 * * *   audit --every-public-company', 22, 30, 'mono_b', 21, (120, 240, 170))
    tx(cr, '$150 A WEEK IN COMPUTE', 22, 84, 'mono_b', 21, (190, 196, 190))
    slap(s, fin(cr), c[1] + 0.5, ox + 340, oy + 100, -2)
    slap(s, P.ticket('HUMAN SHORT-SELLERS', 'SIX DEEP TAKEDOWNS A YEAR, OF 50,000 STOCKS', w=660, s=1.5, seed=12), c[3] + 0.4, ox + 360, oy + 260, 2)
    r = np.random.default_rng(8)
    st, sd = card(540, 330, (34, 38, 42), 6)
    tx(st, 'LOADING DOCKS, DAILY', 16, 10, size=16, col=(170, 176, 190))
    for i in range(6):
        x, y = 16 + (i % 3) * 174, 44 + (i // 3) * 140
        box(sd, x, y, x + 162, y + 128, fill=(52, 58, 62, 255), out=(90, 96, 104, 255), w=1)
        box(sd, x + 20, y + 30, x + 142, y + 70, out=(130, 136, 144, 255), w=1.4)
        for k in range(int(r.integers(0, 2))):
            box(sd, x + 40 + k * 40, y + 78, x + 58 + k * 40, y + 108, fill=(170, 176, 184, 255))
    ax, ay = ox + 300, oy + 600
    slap(s, fin(st), c[6] + 0.4, ax, ay, -2)
    fl, fd = card(380, 250, (238, 234, 222), 7)
    tx(fl, 'SUBSIDIARY FILING', 18, 14, size=16)
    tx(fl, 'UNITS SHIPPED', 18, 60, 'type', 24, INK)
    tx(fl, '4,000 / DAY', 18, 104, 'disp', 54, INK)
    bx, by = ox + 820, oy + 560
    slap(s, fin(fl), c[6] + 1.6, bx, by, 3)
    mark(s, c[6] + 3.2, ax, ay, 300, 190, dur=0.9)
    mark(s, c[6] + 4.2, bx, by + 10, 220, 120, dur=0.7)
    sc, sd2 = card(420, 230, (236, 232, 216), 15)
    tx(sc, 'MARKET CAP, BEFORE LUNCH', 20, 14, size=17)
    cx, cy = ox + 830, oy + 250
    slap(s, fin(sc), c[7] + 0.4, cx, cy, -2)
    s.stroke(c[7] + 1.2, 0.8, Stroke([np.array([(cx - 170 + x, cy - 40 + y) for x, y in ((0, 0), (70, 6), (120, -4), (150, 60), (176, 110), (250, 116), (330, 120))], float)], P.RED, 8), tool='marker')
    s.write(c[7] + 2.3, 0.5, HandText('-50%', 'marker', 64, P.RED), cx + 20, cy - 110, -5, tool='marker')


JOIN = ('and', 'or', 'that', 'to', 'because', 'while', 'without', 'before', 'so', 'when', 'for', 'with', 'from', 'by', 'against', 'across')


def pieces(t):
    """split a caption that would run to three lines at the clause boundary nearest its middle"""
    if cap_sprite(t).nlines <= 2:
        return [t]
    words, pos, best = t.split(' '), 0, None
    for i, w in enumerate(words[:-1]):
        pos += len(w) + 1
        sc = abs(pos - len(t) / 2) - (40 if w[-1] in ',;:.' else 0) - (15 if words[i + 1] in JOIN else 0)
        if 0.25 * len(t) < pos < 0.75 * len(t) and (best is None or sc < best[0]):
            best = (sc, i)
    i = best[1]
    return pieces(' '.join(words[:i + 1])) + pieces(' '.join(words[i + 1:]))


def capx(s, key, t):
    ps = pieces(t)
    t0 = s.cap(key, ps[0])
    for k, p in enumerate(ps[1:]):
        s.cap('%s_%d' % (key, k), p)
    return t0


VIG = dict(agade=v_agade, pnp=v_pnp, ffi=v_ffi, lk99=v_lk99, cuda=v_cuda, short=v_short)
WX, SUBX, SUBD = 1700, 3900, 1960


def mid_face(n, sub):
    f = P.domino_face(n, sub['t'], sub['b'], sub['p'], sub['w'], '')
    return Sprite(f.a, 0, f.a.shape[0] / 2, 1 / 0.72)


def make_chain(ci, spec):
    class Chain(Late):
        name, slug, fin, fout = 'c%d' % (ci + 1), spec['slug'], 0.4, 0.3
        tod, lamp_r = 0.72 + 0.015 * ci, (1400, 900)
        rect = (-500, -720, SUBX + len(spec['subs']) * SUBD + 100, 640)

        def build(s):
            n = ci + 1
            s.falls = []
            s.hold('intro', 1.3)
            tf = s.hold('call', 0.5 + 8.0)
            s.fall(P.Domino(P.domino_face(n, *spec['hero'], ''), 0, -95), tf, True)
            c = [capx(s, 'h%d' % i, tx_) for i, tx_ in enumerate(spec['caps'])]
            te = s.hold('hgap', 0.7)
            VIG[spec['vig']](s, WX + 40, -500, c)
            y = -430
            for (i, tx_) in spec['slips']:
                sp, h = slip(tx_)
                slap(s, sp, c[i] + 0.7, WX + 1500, y + h / 2, (1.5, -2, 1)[len(s.falls) % 3] + (y % 3 - 1))
                y += h + 30
            s.key(0, 750, 0, 1.0)
            s.key(c[0] - 0.3, 770, 0, 1.0)
            ts = c[spec['slips'][0][0]]
            s.key(c[0] + 1.0, WX + 600, -66, 1.16)
            s.key(ts - 0.4, WX + 610, -62, 1.18)
            s.key(ts + 0.9, WX + 945, -30, 1.0)
            s.key(te, WX + 950, -26, 1.02)
            for j, sub in enumerate(spec['subs']):
                x = SUBX + j * SUBD
                tm = s.hold('m%d' % j, 1.2)
                tfj = s.hold('f%d' % j, 0.45 + 2.8)
                s.fall(P.Domino(mid_face(n, sub), x, -150, t=54), tfj, False)
                cs = [capx(s, 's%d_%d' % (j, i), tx_) for i, tx_ in enumerate(sub['caps'])]
                te = s.hold('g%d' % j, 0.6)
                slap(s, ecard(sub['card']), tfj + 1.3, x + 1480, -268, (-1.5, 2, -1)[j % 3])
                y = -100
                for (i, tx_) in sub['slips']:
                    sp, h = slip(tx_)
                    slap(s, sp, cs[i] + 0.7, x + 1480, y + h / 2, (2, -1.5, 1)[i % 3])
                    y += h + 24
                s.key(tm, s.keys[-1][1], s.keys[-1][2], s.keys[-1][3])
                s.key(tm + 1.2, x + 915, 22, 1.0)
                s.key(te, x + 925, 26, 1.02)
            for i, tx_ in enumerate(spec.get('outro', [])):
                capx(s, 'o%d' % i, tx_)
            s.hold('end', 0.8)
            s.live.insert(0, s.doms)

        def fall(s, d, t, big):
            s.falls.append((d, t))
            s.snd(t + 0.45, 'clack', vol=1.4 if big else 0.9)
            s.shakes.append((t + 0.45, 12 if big else 7))
            s.at(t + 0.45, lambda pl: d.draw(pl.img, pl.M, 1.0))

        def doms(s, fr, C, t):
            cx = xf(np.linalg.inv(C), W / 2, H / 2)[0]
            for d, t0 in s.falls:
                if abs(d.x + d.L / 2 - cx) < 2600:
                    th = ei(seg(t, t0, t0 + 0.45), 2.4)
                    if th < 1.0:
                        d.draw(fr, C, th)

        def lamp_gain(s, t):
            return 0.5

        def camera(s, t):
            C = Desk.camera(s, t)
            s.lamp_at = (xf(np.linalg.inv(C), W / 2, H / 2)[0], -60)
            return C

        def blinds_at(s, t):
            return (BL[0], BL[1], BL[2], round(t * 1.2, 1), BL[4], BL[5])
    Chain.__name__ = 'C%d' % (ci + 1)
    return Chain


SCENES_C = [make_chain(i, sp) for i, sp in enumerate(CHAINS)]
