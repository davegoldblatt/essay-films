"""Procedural desk props. Everything returns engine.Sprite (premultiplied RGBA)."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from .engine import *

INK = (34, 34, 40)
PAPER = (231, 226, 212)
GREEN = (24, 150, 96)
RED = (198, 44, 34)
GRAPH = (74, 74, 82)


def paper_tex(wpx, hpx, tint=PAPER, seed=0, grain=1.0):
    rng = np.random.default_rng(seed)
    n = noise(wpx, hpx, wpx // 110 + 2, hpx // 110 + 2, rng) - 0.5
    f = rng.random((hpx, wpx), dtype=np.float32) - 0.5
    img = np.array(tint, np.float32) + ((n * 8 + f * 5) * grain)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def sheet(w, h, s=1.0, seed=0, tint=PAPER, edge=True):
    im = paper_tex(int(round(w * s)), int(round(h * s)), tint, seed)
    d = ImageDraw.Draw(im, 'RGBA')
    if edge:
        d.rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], outline=(0, 0, 0, 46))
    return im, d


def aa(im, fn, ss=3):
    """draw antialiased shapes: fn(draw, k) draws at k-times scale onto a layer"""
    big = Image.new('RGBA', (im.size[0] * ss, im.size[1] * ss), (0, 0, 0, 0))
    fn(ImageDraw.Draw(big, 'RGBA'), ss)
    im.alpha_composite(big.resize(im.size, Image.LANCZOS))


def greek(d, x, y, w, n, lh, th, rng, color=(86, 86, 94, 255), last=0.6, indent=0, bold=None, k=1.0):
    """word-like bars. bold: list of (line, start_frac, len_frac) drawn dark and thicker -> returns their rects"""
    rects = []
    for i in range(n):
        lw = w * (last + rng.random() * 0.25 if i == n - 1 else 1.0)
        cx = x + (indent if i == 0 else 0)
        yy = y + i * lh
        while cx < x + lw - 6 * k:
            ww = (10 + rng.random() * 46) * k
            ww = min(ww, x + lw - cx)
            d.rectangle([cx, yy, cx + ww, yy + th], fill=color)
            cx += ww + 7 * k
        if bold:
            for (li, a, b) in bold:
                if li == i:
                    r = [x + w * a, yy - th * 0.35, x + w * (a + b), yy + th * 1.35]
                    d.rectangle(r, fill=(232, 227, 214, 255))
                    d.rectangle([r[0] + 4 * k, yy - th * 0.2, r[2] - 4 * k, yy + th * 1.2], fill=(28, 28, 34, 255))
                    rects.append(r)
    return rects


def gadget(d, cx, cy, r, depth, k, rot=0.0, col=(30, 30, 36, 255), rng=None, lw=1.6):
    """the bizarre recursive gadget: wheels inside wheels with skip chords"""
    n = 5
    pts = []
    for i in range(n):
        a = rot + i * 2 * math.pi / n + (0.22 if i % 2 else 0)
        rr = r * (0.62 if i % 2 else 0.74)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    for i in range(n):
        d.line([pts[i], pts[(i + 2) % n]], fill=col, width=max(1, int(lw * k)))
        d.line([(cx, cy), pts[i]], fill=col[:3] + (120,), width=max(1, int(lw * k * 0.7)))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=max(1, int(lw * k)))
    q = r * 0.09
    d.rectangle([cx - q, cy - q, cx + q, cy + q], fill=col)
    if depth > 0:
        for i, p in enumerate(pts):
            gadget(d, p[0], p[1], r * (0.30 if i % 2 else 0.36), depth - 1, k, rot + i * 1.3 + 0.4, col, rng, lw * 0.8)
    else:
        for p in pts:
            d.ellipse([p[0] - q, p[1] - q, p[0] + q, p[1] + q], fill=col)


def math_paper(variant, s=1.6, special=False):
    w, h = 170, 220
    rng = np.random.default_rng(1000 + variant)
    im, d = sheet(w, h, s, seed=variant, tint=(233 - variant % 3 * 2, 228 - variant % 4, 215 - variant % 5))
    k = s
    c = (92, 92, 100, 255)
    d.rectangle([16 * k, 13 * k, (w - 16) * k, 13.6 * k], fill=(120, 120, 128, 255))
    if special:
        t = text('UNIQUE GAMES\nCONJECTURE:\nA PROOF', 'tex_b', 10.6, (20, 20, 26), align='c', lead=1.12, s=s, anchor='tc')
        im.alpha_composite(Image.fromarray(_unpremult(t.a)), (int(w * k / 2 - t.ax), int(22 * k - t.ay)))
        y = 66
    else:
        tw = 70 + rng.random() * 50
        d.rectangle([(w - tw) / 2 * k, 24 * k, (w + tw) / 2 * k, 28.5 * k], fill=(36, 36, 42, 255))
        tw2 = tw * (0.5 + rng.random() * 0.4)
        d.rectangle([(w - tw2) / 2 * k, 33 * k, (w + tw2) / 2 * k, 37.5 * k], fill=(36, 36, 42, 255))
        d.rectangle([(w - 34) / 2 * k, 45 * k, (w + 34) / 2 * k, 47.2 * k], fill=c)
        y = 58
    greek(d, 30 * k, y * k, (w - 60) * k, 5, 5.2 * k, 1.9 * k, rng, c, k=k * 0.45)
    y += 34
    if variant % 3 == 0:
        d.rectangle([58 * k, (y + 2) * k, 112 * k, (y + 5) * k], fill=(40, 40, 46, 255))
        y += 13
    if variant % 4 == 1:
        def fig(dd, ss_):
            gadget(dd, 85 * k * ss_, (y + 26) * k * ss_, 22 * k * ss_, 1, k * ss_, variant, lw=0.5)
        aa(im, fig)
        y += 56
    colw = (w - 44) / 2
    nl = int((h - y - 16) / 5.2)
    for cx_ in (18, 18 + colw + 8):
        greek(d, cx_ * k, y * k, colw * k, nl, 5.2 * k, 1.9 * k, rng, c, k=k * 0.45)
    return with_shadow(from_pil(im, s), 5, 0.42)


def _unpremult(a):
    a = a.astype(np.float32)
    al = np.maximum(a[..., 3:4], 1)
    out = a.copy()
    out[..., :3] = np.clip(a[..., :3] * 255.0 / al, 0, 255)
    return out.astype(np.uint8)


def paste(im, spr, x, y):
    """paste a sprite (at its own px scale) with its anchor at px (x,y)"""
    im.alpha_composite(Image.fromarray(_unpremult(spr.a)), (int(round(x - spr.ax)), int(round(y - spr.ay))))


def ugc_page(s=1.5):
    """the alien proof, large. returns sprite + anchors (world units from top-left)"""
    w, h = 900, 1200
    rng = np.random.default_rng(42)
    im, d = sheet(w, h, s, seed=5)
    k = s
    A = {}
    paste(im, text('AEON  /  INTERNAL RUN  /  2026-10-06', 'mono', 13, (110, 110, 118), s=s), 80 * k, 52 * k)
    paste(im, text('318 / 722', 'mono', 13, (110, 110, 118), s=s, anchor='tr'), (w - 80) * k, 52 * k)
    d.rectangle([80 * k, 76 * k, (w - 80) * k, 77 * k], fill=(120, 120, 128, 255))
    paste(im, text('A Proof of the\nUnique Games Conjecture', 'tex_b', 44, (18, 18, 24), align='c', lead=1.16, s=s, anchor='tc'), w * k / 2, 104 * k)
    paste(im, text('Abstract.', 'tex_b', 18, (18, 18, 24), s=s), 150 * k, 248 * k)
    greek(d, 150 * k, 280 * k, 600 * k, 4, 22 * k, 7.5 * k, rng, (84, 84, 92, 255), indent=0, k=k * 1.6)
    paste(im, text('1   Introduction', 'tex_b', 24, (18, 18, 24), s=s), 80 * k, 392 * k)
    bold = [(1, 0.12, 0.17), (3, 0.55, 0.2), (5, 0.26, 0.15)]
    rects = greek(d, 80 * k, 440 * k, 740 * k, 8, 24 * k, 8 * k, rng, (84, 84, 92, 255), indent=26 * k, bold=bold, k=k * 1.7)
    A['bold'] = [(r[0] / k, r[1] / k, r[2] / k, r[3] / k) for r in rects]

    def fig(dd, ss_):
        gadget(dd, 450 * k * ss_, 782 * k * ss_, 132 * k * ss_, 2, k * ss_, 0.3, lw=1.3)
    aa(im, fig, 2)
    A['fig'] = (450, 782, 150)
    paste(im, text('Figure 1.  The recursive noise-test gadget.', 'tex_i', 17, (40, 40, 46), s=s, anchor='tc'), w * k / 2, 934 * k)
    paste(im, text('References', 'tex_b', 22, (18, 18, 24), s=s), 80 * k, 992 * k)
    y = 1032
    for i in range(7):
        paste(im, text('[%d]' % (i + 1), 'tex', 15, (60, 60, 68), s=s), 80 * k, (y - 6) * k)
        greek(d, 122 * k, y * k, 698 * k, 1, 20 * k, 6.5 * k, rng, (96, 96, 104, 255), last=0.5 + rng.random() * 0.45, k=k * 1.5)
        y += 21
    A['refs'] = (72, 1020, 828, 1180)
    sp = with_shadow(from_pil(im, s, 0, 0), 16, 0.5)
    return sp, A


def lined_pad(w=620, h=800, s=1.0, seed=3, tint=(236, 229, 196)):
    im, d = sheet(w, h, s, seed=seed, tint=tint)
    k = s
    for y in range(90, h - 20, 38):
        d.rectangle([0, y * k, w * k, y * k + max(1, k * 1.2)], fill=(120, 150, 190, 110))
    d.rectangle([70 * k, 0, 70 * k + max(1, k * 1.4), h * k], fill=(210, 90, 90, 130))
    d.rectangle([0, 0, w * k, 46 * k], fill=(120, 60, 50, 255))
    d.rectangle([0, 44 * k, w * k, 47 * k], fill=(0, 0, 0, 50))
    return im, d


def phone(kind, s=2.0):
    w, h = 300, 610
    k = s
    im = Image.new('RGBA', (int(w * k), int(h * k)), (0, 0, 0, 0))

    def body(dd, ss_):
        q = k * ss_
        dd.rounded_rectangle([0, 0, w * q - 1, h * q - 1], radius=46 * q, fill=(18, 18, 22, 255), outline=(70, 70, 78, 255), width=int(2 * q))
        dd.rounded_rectangle([11 * q, 11 * q, (w - 11) * q, (h - 11) * q], radius=37 * q, fill=(6, 7, 10, 255) if kind != 'off' else (10, 10, 13, 255))
        dd.rounded_rectangle([(w / 2 - 38) * q, 22 * q, (w / 2 + 38) * q, 42 * q], radius=10 * q, fill=(0, 0, 0, 255))
    aa(im, body, 2)
    if kind == 'text':
        paste(im, text('Scott', 'serif_b', 24, (236, 236, 240), s=s, anchor='tc'), w * k / 2, 62 * k)
        d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle([24 * k, 104 * k, (w - 24) * k, 105 * k], fill=(60, 60, 70, 255))

        def bub(dd, ss_):
            q = k * ss_
            dd.rounded_rectangle([36 * q, 300 * q, (w - 24) * q, 478 * q], radius=26 * q, fill=(40, 122, 240, 255))
        aa(im, bub, 2)
        paste(im, text('it read like someone wrote it on psychedelics', 'serif', 27.5, (255, 255, 255), maxw=210, lead=1.18, s=s), 52 * k, 316 * k)
        paste(im, text('Delivered', 'mono', 12, (130, 130, 140), s=s, anchor='tr'), (w - 28) * k, 486 * k)
    if kind == 'notif':
        paste(im, text('11:47', 'serif_r', 76, (240, 240, 244), s=s, anchor='tc'), w * k / 2, 84 * k)
        paste(im, text('Friday, November 20', 'mono', 13.5, (170, 170, 180), s=s, anchor='tc'), w * k / 2, 176 * k)

        def card(dd, ss_):
            q = k * ss_
            dd.rounded_rectangle([22 * q, 236 * q, (w - 22) * q, 492 * q], radius=24 * q, fill=(44, 46, 54, 255))
        aa(im, card, 2)
        paste(im, text('JUST RELEASED', 'mono_b', 12.5, (116, 232, 160), s=s, track=1), 40 * k, 252 * k)
        paste(im, text('A formal proof of the Riemann Hypothesis', 'serif_b', 25, (246, 246, 250), maxw=226, lead=1.14, s=s), 40 * k, 278 * k)
        paste(im, text('Levent Alpöge + Claude.\n17,000,000 lines of Lean.\nNo paper attached.', 'serif', 20, (200, 200, 210), lead=1.24, s=s), 40 * k, 380 * k)
    sp = with_shadow(from_pil(im, s), 14, 0.6)
    return sp


def slide_handout(s=1.5):
    w, h = 940, 540
    k = s
    im, d = sheet(w, h, s, seed=11, tint=(238, 236, 228))
    d.rectangle([26 * k, 26 * k, (w - 26) * k, (h - 26) * k], outline=(60, 60, 70, 255), width=max(1, int(1.5 * k)))
    d.rectangle([26 * k, 26 * k, 58 * k, (h - 26) * k], fill=(26, 66, 92, 255))
    paste(im, text('The Riemann Hypothesis:', 'texs_b', 56, (16, 22, 34), s=s), 104 * k, 120 * k)
    t2 = text('Past, Present, and Future', 'tex_i', 54, (16, 22, 34), s=s)
    paste(im, t2, 104 * k, 204 * k)
    f = font('tex_i', 54 * s)
    x_past = f.getlength('Past') / s
    x_all = f.getlength('Past, Present, and Future') / s
    paste(im, text('James Maynard', 'tex', 32, (40, 46, 58), s=s), 104 * k, 340 * k)
    paste(im, text('RIEMANN 200   /   PLENARY   /   SAT 21 NOV, 09:00', 'mono', 15, (90, 96, 108), s=s, track=0.6), 104 * k, 446 * k)
    A = dict(strike=(104 + x_past + 6, 204 + 40, 104 + x_all + 6, 204 + 40), past=(104, 204, 104 + x_past, 270))
    return with_shadow(from_pil(im, s, 0, 0), 14, 0.5), A


LEAN = ['theorem step_%07d (s : Complex) (h : zeta s = 0) :', '  lemma aux_%07d : forall n, P n -> Q (n + 1) := by',
        '    intro n hn; exact transport_%05d hn', '    simp only [weil_%05d, frob_eq, norm_le] at h',
        '    refine <_, bound_%07d _ (by positivity)>', '    rcases h with <a, b, hab> | hneg',
        '  have key_%07d := gadget.rec (k := %d) h', '    nlinarith [sq_nonneg (a - b), key_%05d]',
        '    apply le_trans (trace_bound_%05d _) ?_', '  termination_by n => n; decreasing_by omega',
        '    exact (purity_%07d.mp hw).elim', '    calc _ <= q ^ (w / 2) := wt_%05d _ _']


def fanfold(s=1.0, tile=3, seed=0):
    """one tile of green-bar tractor paper, w=760, length=720 (travel along +y)"""
    w, L = 760, 720
    k = s
    rng = np.random.default_rng(seed)
    im = paper_tex(int(w * k), int(L * k), (240, 240, 232), seed)
    d = ImageDraw.Draw(im, 'RGBA')
    lh = 20
    for i in range(L // lh):
        if (i // 3) % 2 == 0:
            d.rectangle([40 * k, i * lh * k, (w - 40) * k, (i + 1) * lh * k], fill=(196, 226, 200, 150))
    for xx in (40, w - 40):
        for y in range(0, L, 6):
            d.rectangle([xx * k, y * k, xx * k + 1, (y + 3) * k], fill=(120, 130, 120, 160))

    def holes(dd, ss_):
        q = k * ss_
        for y in range(20, L, 40):
            for xx in (20, w - 20):
                dd.ellipse([(xx - 7) * q, (y - 7) * q, (xx + 7) * q, (y + 7) * q], fill=(34, 24, 18, 255))
    aa(im, holes, 2)
    f = font('mono', 13.2 * s)
    for i in range(L // lh):
        ln = LEAN[int(rng.integers(len(LEAN)))]
        nums = tuple(int(rng.integers(10000, 9999999)) for _ in range(ln.count('%')))
        d.text((62 * k, (i * lh + 2.5) * k), (ln % nums)[:78], font=f, fill=(30, 46, 40, 255))
    for y in (0, L - 1):
        for x in range(0, w, 8):
            d.rectangle([x * k, y * k, (x + 4) * k, y * k + 1], fill=(100, 110, 100, 200))
    return from_pil(im, s, 0, 0)


def check_poly(cx, cy, sz):
    p = [(-0.5, 0.02), (-0.33, -0.16), (-0.12, 0.08), (0.36, -0.46), (0.52, -0.28), (-0.12, 0.42)]
    return [(cx + x * sz, cy + y * sz) for x, y in p]


def stamp_mark(label, color=GREEN, size=64, check=True, s=1.5, seed=1, sub=None):
    f = font('disp', size * s)
    tw = f.getlength(label) + size * s * 0.06 * len(label)
    padx, pady = size * s * 0.42, size * s * 0.3
    chk = size * s * 1.05 if check else 0
    w = int(tw + chk + 2 * padx + 8)
    hh = int(size * s * 1.34 + 2 * pady + (size * s * 0.42 if sub else 0))
    im = Image.new('RGBA', (w, hh), (0, 0, 0, 0))

    def border(dd, ss_):
        dd.rounded_rectangle([3 * ss_, 3 * ss_, (w - 3) * ss_, (hh - 3) * ss_], radius=size * s * 0.2 * ss_, outline=color + (255,), width=int(size * s * 0.085 * ss_))
        dd.rounded_rectangle([size * s * 0.15 * ss_, size * s * 0.15 * ss_, (w - size * s * 0.15) * ss_, (hh - size * s * 0.15) * ss_], radius=size * s * 0.12 * ss_, outline=color + (255,), width=max(1, int(size * s * 0.025 * ss_)))
        if check:
            dd.polygon([(x * ss_, y * ss_) for x, y in check_poly(padx + tw + chk * 0.55, pady + size * s * 0.72, chk * 0.86)], fill=color + (255,))
    aa(im, border, 2)
    d = ImageDraw.Draw(im, 'RGBA')
    x = padx
    for ch in label:
        d.text((x, pady - size * s * 0.02), ch, font=f, fill=color + (255,))
        x += f.getlength(ch) + size * s * 0.06
    if sub:
        fs = font('mono_b', size * s * 0.25)
        d.text((padx, pady + size * s * 1.22), sub, font=fs, fill=color + (255,))
    arr = np.asarray(im).copy()
    rng = np.random.default_rng(seed)
    n = noise(w, hh, w // 26 + 2, hh // 26 + 2, rng)
    fz = rng.random((hh, w), dtype=np.float32)
    ink = np.clip(0.55 + n * 0.75, 0, 1) * (fz > 0.07)
    arr[..., 3] = (arr[..., 3] * ink * 0.93).astype(np.uint8)
    return from_pil(Image.fromarray(arr), s)


def stamp_tool(s=1.0, color=(60, 44, 34)):
    w, h = 380, 190
    k = s
    im = Image.new('RGBA', (int((w + 20) * k), int((h + 60) * k)), (0, 0, 0, 0))

    def draw(dd, ss_):
        q = k * ss_
        dd.rounded_rectangle([10 * q, 40 * q, (w + 10) * q, (h + 40) * q], radius=16 * q, fill=(36, 34, 38, 255), outline=(16, 16, 18, 255), width=int(3 * q))
        dd.rounded_rectangle([24 * q, 54 * q, (w - 4) * q, (h + 26) * q], radius=12 * q, fill=(52, 50, 56, 255))
        cx, cy = (w / 2 + 10) * q, (h / 2 + 40) * q
        for i in range(24, 0, -1):
            r = 78 * q * i / 24
            c = 70 + (24 - i) * 4
            dd.ellipse([cx - r - 6 * q * (1 - i / 24), cy - r - 9 * q * (1 - i / 24), cx + r - 6 * q * (1 - i / 24), cy + r - 9 * q * (1 - i / 24)], fill=(min(255, c + 60), min(255, c + 22), max(0, c - 22), 255))
        dd.ellipse([cx - 80 * q, cy - 80 * q, cx + 80 * q, cy + 80 * q], outline=(40, 26, 18, 255), width=int(3 * q))
    aa(im, draw, 2)
    return with_shadow(from_pil(im, s), 22, 0.55)


def tool(kind, s=1.0):
    """writing tools seen from above; anchor at the tip, body along +x"""
    L = {'pencil': 560, 'marker': 470, 'crayon': 330, 'pen': 500}[kind]
    hw = {'pencil': 13, 'marker': 26, 'crayon': 17, 'pen': 10}[kind]
    k = s
    pad = 8
    im = Image.new('RGBA', (int((L + 2 * pad) * k), int((2 * hw + 2 * pad) * k)), (0, 0, 0, 0))

    def draw(dd, ss_):
        q = k * ss_
        o = pad * q
        cy = o + hw * q
        if kind == 'pencil':
            dd.polygon([(o, cy), (o + 62 * q, cy - hw * q), (o + 62 * q, cy + hw * q)], fill=(222, 184, 132, 255))
            dd.polygon([(o, cy), (o + 19 * q, cy - hw * q * 0.31), (o + 19 * q, cy + hw * q * 0.31)], fill=(48, 48, 54, 255))
            for i, c in enumerate([(236, 178, 28), (250, 204, 60), (214, 152, 16)]):
                y0 = cy - hw * q + i * (2 * hw * q / 3)
                dd.rectangle([o + 62 * q, y0, o + (L - 76) * q, y0 + 2 * hw * q / 3 + 1], fill=c + (255,))
            dd.rectangle([o + (L - 76) * q, cy - hw * q, o + (L - 40) * q, cy + hw * q], fill=(176, 180, 186, 255))
            for xx in (L - 70, L - 60, L - 50):
                dd.rectangle([o + xx * q, cy - hw * q, o + (xx + 3) * q, cy + hw * q], fill=(120, 124, 130, 255))
            dd.rounded_rectangle([o + (L - 40) * q, cy - hw * q, o + L * q, cy + hw * q], radius=6 * q, fill=(226, 136, 138, 255))
        elif kind == 'marker':
            dd.polygon([(o, cy - 7 * q), (o + 26 * q, cy - 12 * q), (o + 26 * q, cy + 12 * q), (o, cy + 3 * q)], fill=(150, 26, 20, 255))
            dd.rectangle([o + 26 * q, cy - 15 * q, o + 70 * q, cy + 15 * q], fill=(40, 40, 46, 255))
            dd.rounded_rectangle([o + 70 * q, cy - hw * q, o + L * q, cy + hw * q], radius=10 * q, fill=(206, 48, 38, 255))
            dd.rectangle([o + 90 * q, cy - hw * q + 5 * q, o + (L - 20) * q, cy - hw * q + 11 * q], fill=(238, 110, 98, 255))
            dd.rectangle([o + 150 * q, cy - 8 * q, o + 330 * q, cy + 10 * q], fill=(244, 240, 232, 255))
            dd.rectangle([o + (L - 90) * q, cy - hw * q, o + (L - 84) * q, cy + hw * q], fill=(150, 26, 20, 255))
        elif kind == 'crayon':
            dd.polygon([(o, cy), (o + 44 * q, cy - hw * q * 0.8), (o + 44 * q, cy + hw * q * 0.8)], fill=(232, 96, 36, 255))
            dd.rounded_rectangle([o + 40 * q, cy - hw * q, o + L * q, cy + hw * q], radius=5 * q, fill=(232, 96, 36, 255))
            dd.rectangle([o + 80 * q, cy - hw * q, o + (L - 40) * q, cy + hw * q], fill=(244, 150, 80, 255))
            dd.rectangle([o + 92 * q, cy - hw * q, o + 100 * q, cy + hw * q], fill=(60, 40, 30, 255))
            dd.rectangle([o + (L - 60) * q, cy - hw * q, o + (L - 52) * q, cy + hw * q], fill=(60, 40, 30, 255))
            dd.rectangle([o + 80 * q, cy - hw * q + 4 * q, o + (L - 40) * q, cy - hw * q + 8 * q], fill=(255, 190, 130, 255))
        else:
            dd.polygon([(o, cy), (o + 30 * q, cy - 5 * q), (o + 30 * q, cy + 5 * q)], fill=(170, 174, 182, 255))
            dd.rounded_rectangle([o + 30 * q, cy - hw * q, o + L * q, cy + hw * q], radius=7 * q, fill=(28, 62, 150, 255))
            dd.rectangle([o + 50 * q, cy - hw * q + 3 * q, o + (L - 30) * q, cy - hw * q + 7 * q], fill=(96, 136, 226, 255))
            dd.rectangle([o + (L - 150) * q, cy - hw * q, o + (L - 144) * q, cy + hw * q], fill=(200, 204, 210, 255))
    aa(im, draw, 2)
    sp = from_pil(im, s, pad * k, (pad + hw) * k)
    sp.sh = shadow_of(sp, 12, 0.5)
    return sp


def card(num, title, sub, hand=False, s=1.5, seed=0, w=340, h=214):
    k = s
    im, d = sheet(w, h, s, seed=20 + seed, tint=(238, 230, 206))
    d.rectangle([0, 46 * k, w * k, 46 * k + max(1, 1.6 * k)], fill=(206, 78, 70, 200))
    for y in range(74, h - 8, 28):
        d.rectangle([0, y * k, w * k, y * k + max(1, k)], fill=(110, 150, 196, 110))
    if hand:
        paste(im, text(str(num), 'hand_b', 40, (70, 70, 78), s=s), 18 * k, 0 * k)
        paste(im, text(title, 'hand_b', 58, (58, 58, 66), s=s, anchor='tc'), w * k / 2, 56 * k)
        paste(im, text(sub, 'hand', 27, (80, 80, 90), maxw=w - 40, align='c', lead=1.0, s=s, anchor='tc'), w * k / 2, 130 * k)
    else:
        paste(im, text(str(num), 'mono_b', 25, (60, 60, 70), s=s), 18 * k, 9 * k)
        paste(im, text(title, 'type', 39, (30, 30, 36), s=s, anchor='tc'), w * k / 2, 70 * k)
        paste(im, text(sub, 'type', 17.5, (84, 84, 92), maxw=w - 44, align='c', lead=1.3, s=s, anchor='tc'), w * k / 2, 136 * k)
    return with_shadow(from_pil(im, s), 9, 0.5)


def ticket(title, sub=None, w=470, h=120, s=1.5, seed=0, tint=(226, 216, 190), fnt='type', size=30):
    k = s
    im, d = sheet(w, h, s, seed=40 + seed, tint=tint)

    def hole(dd, ss_):
        q = k * ss_
        dd.ellipse([20 * q, (h / 2 - 10) * q, 40 * q, (h / 2 + 10) * q], fill=(40, 28, 20, 255))
    aa(im, hole, 2)
    paste(im, text(title, fnt, size, (30, 30, 36), s=s), 60 * k, (h / 2 - (size * 0.92 if sub else size * 0.55)) * k)
    if sub:
        paste(im, text(sub, 'mono', 16, (96, 92, 84), s=s), 61 * k, (h / 2 + size * 0.36) * k)
    arr = np.asarray(im).copy()
    yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
    hole_m = ((xx - 30 * k) ** 2 + (yy - h / 2 * k) ** 2) < (9 * k) ** 2
    arr[hole_m, 3] = 0
    return with_shadow(from_pil(Image.fromarray(arr), s), 8, 0.5)


def sticker(lines, s=1.5, tint=(248, 208, 46), size=40):
    f = font('disp', size * s)
    tw = max(f.getlength(l) for l in lines)
    w = int(tw + size * s * 1.1)
    h = int(size * s * 1.2 * len(lines) + size * s * 0.6)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))

    def bg(dd, ss_):
        dd.rounded_rectangle([0, 0, w * ss_ - 1, h * ss_ - 1], radius=size * s * 0.3 * ss_, fill=tint + (255,))
        dd.rounded_rectangle([size * s * 0.13 * ss_, size * s * 0.13 * ss_, (w - size * s * 0.13) * ss_, (h - size * s * 0.13) * ss_], radius=size * s * 0.2 * ss_, outline=(24, 24, 28, 255), width=max(1, int(size * s * 0.05 * ss_)))
    aa(im, bg, 2)
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text(((w - f.getlength(l)) / 2, size * s * 0.2 + i * size * s * 1.2), l, font=f, fill=(24, 24, 28, 255))
    return with_shadow(from_pil(im, s), 5, 0.45)


PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
IVORY = (236, 229, 210)


def _ivory(w, h, s, seed):
    k = s
    im = paper_tex(int(w * k), int(h * k), IVORY, seed, grain=0.5)
    arr = np.asarray(im).astype(np.float32)
    yy = np.linspace(-1, 1, arr.shape[0])[:, None]
    xx = np.linspace(-1, 1, arr.shape[1])[None, :]
    arr[..., :3] *= (1 - 0.05 * (xx * 0.6 + yy))[..., None] * 1.0
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return im


def _round_mask(im, r):
    m = Image.new('L', (im.size[0] * 2, im.size[1] * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, m.size[0] - 1, m.size[1] - 1], radius=r * 2, fill=255)
    im.putalpha(m.resize(im.size, Image.LANCZOS))
    return im


def domino_face(n, title, body, pct, when, also, s=1.0, w=1500, h=780):
    k = s
    im = _round_mask(_ivory(w, h, s, 60 + n), 40 * k)

    def deco(dd, ss_):
        q = k * ss_
        dd.rounded_rectangle([5 * q, 5 * q, (w - 5) * q, (h - 5) * q], radius=36 * q, outline=(150, 140, 118, 255), width=int(3 * q))
        dd.rounded_rectangle([14 * q, 14 * q, (w - 14) * q, (h - 14) * q], radius=28 * q, outline=(255, 252, 240, 200), width=int(2 * q))
        dd.rectangle([352 * q, 44 * q, 358 * q, (h - 44) * q], fill=(60, 54, 44, 255))
        dd.rectangle([358 * q, 44 * q, 361 * q, (h - 44) * q], fill=(255, 252, 240, 180))
        for (px, py) in PIPS[n]:
            cx, cy = (184 + px * 96) * q, (h / 2 + py * 190) * q
            r = 46 * q
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(24, 22, 24, 255))
            dd.ellipse([cx - r * 0.86 + 4 * q, cy - r * 0.86 + 5 * q, cx + r * 0.86 + 4 * q, cy + r * 0.86 + 5 * q], fill=(44, 42, 46, 255))
            dd.ellipse([cx - r * 0.5 - 12 * q, cy - r * 0.5 - 14 * q, cx - 6 * q, cy - 8 * q], fill=(80, 78, 84, 150))
    aa(im, deco, 2)
    tsp = text(title, 'disp', 62, (22, 22, 26), maxw=1028, lead=1.12, s=s)
    paste(im, tsp, 410 * k, 44 * k)
    ty = 44 + len(tsp.lines) * 62 * 1.12 + 28
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([410 * k, ty * k, 1440 * k, (ty + 3) * k], fill=(22, 22, 26, 255))
    paste(im, text('MY CALL', 'mono_b', 20, RED, s=s, track=2), 410 * k, (ty + 26) * k)
    paste(im, text(body, 'serif', 38, (26, 26, 32), maxw=585, lead=1.22, s=s), 410 * k, (ty + 62) * k)
    paste(im, text(pct, 'disp', 204, (22, 22, 26), s=s, anchor='tr'), 1448 * k, (ty + 8) * k)
    paste(im, text(when, 'mono_b', 24, RED, s=s, anchor='tr', track=1.5), 1440 * k, (ty + 296) * k)
    if also:
        d.rectangle([410 * k, (h - 118) * k, 1440 * k, (h - 116.5) * k], fill=(120, 112, 96, 255))
        paste(im, text('SAME CHAIN', 'mono_b', 17, (120, 112, 96), s=s, track=2), 410 * k, (h - 104) * k)
        paste(im, text(also, 'mono', 19.5, (70, 66, 60), maxw=1030, lead=1.3, s=s), 410 * k, (h - 78) * k)
    return from_pil(im, s, 0, h * k / 2)


def domino_mini(pct, label, s=1.5, w=300, h=150, seed=0):
    k = s
    im = _round_mask(_ivory(w, h, s, 200 + seed), 16 * k)

    def deco(dd, ss_):
        q = k * ss_
        dd.rounded_rectangle([2 * q, 2 * q, (w - 2) * q, (h - 2) * q], radius=15 * q, outline=(150, 140, 118, 255), width=int(2 * q))
    aa(im, deco, 2)
    paste(im, text(pct, 'disp', 70, (22, 22, 26), s=s, anchor='tl'), 20 * k, 8 * k)
    paste(im, text(label, 'mono_b', 15.5, (60, 56, 50), maxw=150, lead=1.2, s=s), 142 * k, 26 * k)
    return from_pil(im, s, 0, h * k / 2)


def domino_edge(h=780, t=74, s=1.0):
    """a standing domino seen from above"""
    k = s
    im = _round_mask(_ivory(t, h, s, 77), 10 * k)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([t * k * 0.47, 6 * k, t * k * 0.53, (h - 6) * k], fill=(70, 62, 50, 255))
    d.rectangle([3 * k, 3 * k, t * k * 0.22, (h - 3) * k], fill=(255, 252, 240, 120))
    d.rectangle([t * k * 0.8, 3 * k, (t - 3) * k, (h - 3) * k], fill=(120, 110, 92, 110))
    return from_pil(im, s, 0, h * k / 2)


class Domino:
    """hinge at (x,y) (centre of its base line); falls toward +x by angle th (0 standing, 1 flat)."""

    def __init__(self, face, x, y, t=74, rot=0.0):
        self.face, self.x, self.y, self.rot = face, x, y, rot
        self.L, self.wid, self.t = face.w, face.h, t
        self.edge = domino_edge(face.h, t, face.s)
        ar = np.zeros((8, 8, 4), np.uint8)
        ar[..., 3] = 255
        self.blk = ar

    def draw(self, dst, C, th, lightdir=(0.62, 0.78)):
        a = th * math.pi / 2
        s_, c_ = math.sin(a), math.cos(a)
        Mr = C @ T(self.x, self.y) @ R(self.rot)
        hw = self.wid / 2
        L, t = self.L, self.t
        lift = L * c_           # height of the top edge
        persp = 1 + 0.10 * c_   # nearer the camera when upright
        # shadow: project along light direction by height
        sx, sy = lightdir[0] * lift * 0.55, lightdir[1] * lift * 0.55
        shq = [(-t * c_, -hw), (L * s_ + sx, -hw * persp + sy), (L * s_ + sx, hw * persp + sy), (-t * c_, hw)]
        sq = np.array([xf(Mr, x + 6, y + 8) for x, y in shq], np.float32)
        put_quad(dst, self.blk, sq, 0.34 + 0.12 * s_)
        if th < 0.999:
            # the top edge strip (thickness), which sits at the far end
            e0 = L * s_
            q = [(e0 - t * c_ * 0.0, -hw * persp), (e0 + t * c_, -hw * persp), (e0 + t * c_, hw * persp), (e0, hw * persp)]
            if th < 0.02:
                q = [(-t, -hw * persp), (0, -hw * persp), (0, hw * persp), (-t, hw * persp)]
            put_quad(dst, self.edge.a, np.array([xf(Mr, x, y) for x, y in q], np.float32))
        if th > 0.02:
            q = [(0, -hw), (L * s_, -hw * persp), (L * s_, hw * persp), (0, hw)]
            qq = np.array([xf(Mr, x, y) for x, y in q], np.float32)
            put_quad(dst, self.face.a, qq)
            dark = (1 - s_) * 0.55
            if dark > 0.01:
                put_quad(dst, self.blk, qq, dark)


def box_sealed(s=1.5):
    w, h = 600, 400
    k = s
    im = paper_tex(int(w * k), int(h * k), (26, 26, 31), 9, grain=0.6)
    im = _round_mask(im.convert('RGB'), 14 * k)

    def deco(dd, ss_):
        q = k * ss_
        dd.rounded_rectangle([3 * q, 3 * q, (w - 3) * q, (h - 3) * q], radius=12 * q, outline=(70, 70, 80, 255), width=int(2 * q))
        dd.rectangle([0, (h / 2 - 3) * q, w * q, (h / 2 + 3) * q], fill=(10, 10, 12, 255))
        dd.rectangle([40 * q, 44 * q, 400 * q, 150 * q], fill=(228, 222, 206, 255))
        cx, cy, r = 470 * q, 290 * q, 66 * q
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(28, 168, 108, 255), outline=(12, 110, 68, 255), width=int(3 * q))
        dd.polygon(check_poly(cx, cy + 4 * q, r * 1.25), fill=(240, 252, 244, 255))
    aa(im, deco, 2)
    paste(im, text('CONTENTS', 'mono_b', 13, (120, 110, 96), s=s, track=2), 54 * k, 54 * k)
    paste(im, text('A proof of the\nRiemann Hypothesis', 'tex_b', 27, (22, 22, 28), lead=1.12, s=s), 54 * k, 74 * k)
    paste(im, text('ZERO-KNOWLEDGE.', 'mono_b', 22, (150, 150, 160), s=s, track=2), 44 * k, 250 * k)
    paste(im, text('DEFINITELY CORRECT.', 'mono_b', 22, (116, 232, 160), s=s, track=2), 44 * k, 290 * k)
    return with_shadow(from_pil(im, s), 20, 0.6)


def doc(kind, s=1.4, seed=0):
    w, h = 460, 600
    k = s
    rng = np.random.default_rng(300 + seed)
    im, d = sheet(w, h, s, seed=70 + seed)
    label = {'src': 'kernel/sched.c', 'proof': 'Theorem 4.2', 'file': 'FORM 10-K  /  EXHIBIT 21'}[kind]
    paste(im, text(label, 'mono_b' if kind != 'proof' else 'tex_b', 22 if kind != 'proof' else 27, (26, 26, 32), s=s), 44 * k, 36 * k)
    d.rectangle([44 * k, 76 * k, (w - 44) * k, 77.4 * k], fill=(110, 110, 118, 255))
    ys = []
    y = 104
    for i in range(16):
        if kind == 'src':
            ind = [0, 22, 44, 44, 66, 44, 22, 0][i % 8]
            ww = (w - 110 - ind) * (0.35 + rng.random() * 0.6)
            greek(d, (64 + ind) * k, y * k, ww * k, 1, 28 * k, 8 * k, rng, (66, 78, 96, 255), last=1.0, k=k * 1.5)
        elif kind == 'proof':
            greek(d, 64 * k, y * k, (w - 110) * k, 1, 28 * k, 8 * k, rng, (84, 84, 92, 255), last=1.0 if i % 5 != 4 else 0.5, k=k * 1.6)
        else:
            d.rectangle([64 * k, y * k, (64 + 120 + rng.random() * 90) * k, (y + 8) * k], fill=(84, 84, 92, 255))
            d.rectangle([(w - 150) * k, y * k, (w - 150 + 40 + rng.random() * 50) * k, (y + 8) * k], fill=(84, 84, 92, 255))
            d.rectangle([64 * k, (y + 17) * k, (w - 46) * k, (y + 17.8) * k], fill=(170, 170, 176, 255))
        ys.append(y + 4)
        y += 29
    sp = with_shadow(from_pil(im, s, 0, 0), 12, 0.5)
    sp.ys = ys
    return sp


def laptop(s=1.3):
    w, h = 800, 540
    k = s
    im = Image.new('RGBA', (int(w * k), int(h * k)), (0, 0, 0, 0))
    g = np.linspace(0, 1, int(h * k), dtype=np.float32)[:, None] * np.ones((1, int(w * k)), np.float32)
    rng = np.random.default_rng(5)
    base = 176 + 26 * (1 - g) + (rng.random(g.shape, dtype=np.float32) - 0.5) * 4
    arr = np.dstack([base, base + 2, base + 6, np.full_like(base, 255)]).clip(0, 255).astype(np.uint8)
    im = _round_mask(Image.fromarray(arr).convert('RGB'), 30 * k)

    def deco(dd, ss_):
        q = k * ss_
        dd.rounded_rectangle([2 * q, 2 * q, (w - 2) * q, (h - 2) * q], radius=29 * q, outline=(120, 124, 132, 255), width=int(2 * q))
        dd.rounded_rectangle([(w / 2 - 34) * q, (h / 2 - 34) * q, (w / 2 + 34) * q, (h / 2 + 34) * q], radius=10 * q, fill=(150, 154, 162, 255))
    aa(im, deco, 2)
    return with_shadow(from_pil(im, s), 22, 0.55)


def sticky(txt, s=1.5, w=230, h=210, tint=(246, 226, 110), key='hand_b', size=40):
    im, d = sheet(w, h, s, seed=91, tint=tint, edge=False)
    paste(im, text(txt, key, size, (50, 50, 58), maxw=w - 36, lead=0.98, s=s), 20 * s, 14 * s)
    return with_shadow(from_pil(im, s), 6, 0.45)


def plank(w=1900, h=330, s=1.0, seed=3):
    rng = np.random.default_rng(seed)
    wpx, hpx = int(w * s), int(h * s)
    fiber = noise(wpx, hpx, wpx // 300 + 2, hpx // 2 + 2, rng) - 0.5
    f2 = noise(wpx, hpx, wpx // 80 + 2, hpx + 2, rng) - 0.5
    yy = np.arange(hpx, dtype=np.float32)[:, None]
    wv = noise(wpx, hpx, wpx // 500 + 2, 3, rng) * 40
    ring = np.sin((yy + wv) * (2 * np.pi / (26 * s)))
    v = np.clip(0.55 + 0.3 * fiber + 0.14 * f2 + 0.12 * ring, 0, 1)
    c0, c1 = np.array([196, 160, 110], np.float32), np.array([236, 208, 160], np.float32)
    img = c0 + (c1 - c0) * v[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    ImageDraw.Draw(im, 'RGBA').rectangle([0, 0, wpx - 1, hpx - 1], outline=(90, 60, 30, 160), width=2)
    return with_shadow(from_pil(im, s, 0, hpx / 2), 12, 0.55)


def kanna(s=1.2):
    w, h = 470, 230
    k = s
    rng = np.random.default_rng(8)
    wpx, hpx = int(w * k), int(h * k)
    fiber = noise(wpx, hpx, wpx // 200 + 2, hpx // 2 + 2, rng) - 0.5
    v = np.clip(0.5 + 0.5 * fiber, 0, 1)
    c0, c1 = np.array([120, 84, 50], np.float32), np.array([172, 128, 84], np.float32)
    img = c0 + (c1 - c0) * v[..., None]
    im = _round_mask(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)), 8 * k)

    def deco(dd, ss_):
        q = k * ss_
        dd.rounded_rectangle([1 * q, 1 * q, (w - 1) * q, (h - 1) * q], radius=8 * q, outline=(60, 38, 20, 255), width=int(2 * q))
        dd.polygon([(170 * q, 26 * q), (290 * q, 26 * q), (270 * q, (h - 26) * q), (150 * q, (h - 26) * q)], fill=(40, 28, 18, 255))
        dd.polygon([(186 * q, 14 * q), (262 * q, 14 * q), (250 * q, (h - 34) * q), (172 * q, (h - 34) * q)], fill=(150, 156, 166, 255))
        dd.polygon([(196 * q, 14 * q), (214 * q, 14 * q), (202 * q, (h - 34) * q), (184 * q, (h - 34) * q)], fill=(214, 220, 228, 255))
        dd.rectangle([120 * q, 30 * q, 126 * q, (h - 30) * q], fill=(60, 38, 20, 120))
    aa(im, deco, 2)
    return with_shadow(from_pil(im, s, 160 * k, h * k / 2), 16, 0.6)


def ribbon(s=1.2):
    w, h = 110, 620
    k = s
    im = Image.new('RGBA', (int(w * k), int(h * k)), (0, 0, 0, 0))

    def deco(dd, ss_):
        q = k * ss_
        dd.polygon([(0, 0), (w * q, 0), (w * q, h * q), (w * q / 2, (h - 50) * q), (0, h * q)], fill=(170, 30, 36, 255))
        dd.rectangle([8 * q, 0, 14 * q, (h - 20) * q], fill=(210, 70, 70, 255))
    aa(im, deco, 2)
    return with_shadow(from_pil(im, s, w * k / 2, 0), 8, 0.5)


# ---------- real essay figures, graphs, memes, and screenshots ----------

def _fit_rgba(path, target_w_px):
    src = Image.open(path).convert('RGBA')
    iw, ih = src.size
    th = max(2, int(round(target_w_px * ih / float(iw))))
    # Flatten transparency over white so dark-mode PNG plots with transparent backgrounds stay readable on paper
    bg = Image.new('RGBA', src.size, (255, 255, 255, 255))
    bg.alpha_composite(src)
    return bg.resize((int(round(target_w_px)), th), Image.Resampling.LANCZOS)


def figure_sheet(path, caption='', tag='', w=860, s=1.5, pad=36, seed=17):
    """Mount an essay graph, chart, or diagram (`assets/fig_XX.png`) onto a desk sheet.

    Attaches `spr.uv(u, v) -> (lx, ly)` mapping normalized `[0..1, 0..1]` image coordinates into
    local desk units relative to the sprite's centre anchor, so `loc(ox, oy, rot, *fig.uv(0.72, 0.28))`
    targets an exact bar, spike, or label on a tilted sheet for red-marker circles or camera pushes.
    """
    k = float(s)
    inner_w = w - 2 * pad
    art = _fit_rgba(path, inner_w * k)
    art_h = art.size[1] / k
    top_h = 44 if tag else 0
    cap_sp = text(caption, 'serif_i', 22, (58, 58, 66), maxw=inner_w, lead=1.18, s=s) if caption else None
    bot_h = (cap_sp.h + 22) if cap_sp is not None else 0
    total_h = pad + top_h + art_h + bot_h + pad

    im, d = sheet(w, total_h, s, seed=seed)
    if tag:
        paste(im, text(tag.upper(), 'mono_b', 15, (96, 96, 106), s=s, track=1.5), pad * k, pad * k)
        d.rectangle([pad * k, (pad + 28) * k, (w - pad) * k, (pad + 29.2) * k], fill=(150, 148, 140, 255))

    ix0, iy0 = int(round(pad * k)), int(round((pad + top_h) * k))
    im.alpha_composite(art, (ix0, iy0))
    d.rectangle([ix0 - 1, iy0 - 1, ix0 + art.size[0], iy0 + art.size[1]], outline=(80, 80, 88, 140), width=max(1, int(round(1.4 * k))))

    if cap_sp is not None:
        paste(im, cap_sp, pad * k, (pad + top_h + art_h + 16) * k)

    spr = with_shadow(from_pil(im, s), 14, 0.52)
    x_left = pad - w / 2.0
    y_top = (pad + top_h) - total_h / 2.0
    spr.uv = lambda u, v: (x_left + float(u) * inner_w, y_top + float(v) * art_h)
    spr.img_size = (inner_w, art_h)
    return spr


def meme_card(path, caption='', w=620, s=1.5, border=20, seed=23):
    """Mount a meme, tweet screenshot, or reaction image at its exact uncropped aspect ratio on thick card stock.

    Attaches `spr.uv(u, v) -> (lx, ly)` for normalized `[0..1, 0..1]` targeting inside the image.
    """
    k = float(s)
    inner_w = w - 2 * border
    art = _fit_rgba(path, inner_w * k)
    art_h = art.size[1] / k
    cap_sp = text(caption, 'mono', 16, (76, 76, 84), maxw=inner_w, lead=1.15, s=s) if caption else None
    bot_extra = (cap_sp.h + 16) if cap_sp is not None else 0
    total_h = border + art_h + bot_extra + border

    im = paper_tex(int(round(w * k)), int(round(total_h * k)), tint=(244, 242, 236), seed=seed, grain=0.45)
    ix0, iy0 = int(round(border * k)), int(round(border * k))
    im.alpha_composite(art, (ix0, iy0))
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([ix0, iy0, ix0 + art.size[0] - 1, iy0 + art.size[1] - 1], outline=(0, 0, 0, 38), width=max(1, int(round(k))))
    if cap_sp is not None:
        paste(im, cap_sp, border * k, (border + art_h + 12) * k)
    im = _round_mask(im.convert('RGB'), 10 * k)

    spr = with_shadow(from_pil(im, s), 16, 0.55)
    x_left = border - w / 2.0
    y_top = border - total_h / 2.0
    spr.uv = lambda u, v: (x_left + float(u) * inner_w, y_top + float(v) * art_h)
    spr.img_size = (inner_w, art_h)
    return spr


def clipping(path, w=780, s=1.5, pad=22, seed=31):
    """Mount a headline, Substack callout, or table screenshot as a clean paper clipping with `spr.uv(u, v)`."""
    return figure_sheet(path, caption='', tag='', w=w, s=s, pad=pad, seed=seed)


def plot_card(
    series,
    x_domain,
    y_domain,
    title='',
    tag='',
    caption='',
    w=860,
    h=540,
    s=1.5,
    pad=36,
    x_scale='linear',
    y_scale='linear',
    x_ticks=(),
    y_ticks=(),
    x_fmt=lambda v: f'{v:g}',
    y_fmt=lambda v: f'{v:g}',
    draw_series=True,
    progress=1.0,
    theme=None,
    seed=29,
):
    """Data-driven Tufte chart sprite built on `essayfilm.plots.DataPlot`.

    Exposes:
      - `spr.uv(u, v) -> (lx, ly)` for normalized `[0..1, 0..1]` plot-box targeting on the card.
      - `spr.data_xy(x_val, y_val) -> (lx, ly)` for exact numeric data targeting (`loc(ox, oy, rot, *card.data_xy(x, y))`
        locks stamps, red-marker circles, and `s.point()` camera pushes to exact data values).
      - `spr.stroke_points(points, ox=0.0, oy=0.0, rot=0.0, progress=1.0)` returning world-space `(wx, wy)` polylines
        so a curve can be drawn live stroke-by-stroke via `Desk.stroke()` over a baked `draw_series=False` axis card.
    """
    from .plots import DataPlot, PlotTheme

    k = float(s)
    top_h = 34 if tag else 0
    cap_sp = text(caption, 'serif_i', 21, (58, 58, 66), maxw=w - 2 * pad, lead=1.18, s=s) if caption else None
    bot_h = (cap_sp.h + 18) if cap_sp is not None else 0
    total_h = h + top_h + bot_h

    im, d = sheet(w, total_h, s, seed=seed)
    if tag:
        paste(im, text(tag.upper(), 'mono_b', 15, (96, 96, 106), s=s, track=1.5), pad * k, (pad * 0.75) * k)
        d.rectangle([pad * k, (pad * 0.75 + 26) * k, (w - pad) * k, (pad * 0.75 + 27.2) * k], fill=(150, 148, 140, 255))

    base_th = theme or PlotTheme()
    scaled_th = PlotTheme(
        ink=base_th.ink,
        muted=base_th.muted,
        axis=base_th.axis,
        rule=base_th.rule,
        bg=None,
        series_default=base_th.series_default,
        font_title=base_th.font_title,
        font_tick=base_th.font_tick,
        font_label=base_th.font_label,
        font_value=base_th.font_value,
        title_size=max(10, int(round(base_th.title_size * k))),
        tick_size=max(9, int(round(base_th.tick_size * k))),
        label_size=max(10, int(round(base_th.label_size * k))),
    )
    outer_px = (pad * k, (pad * 0.6 + top_h) * k, (w - pad) * k, (h + top_h - pad * 0.4) * k)
    plot_px = DataPlot(
        outer_px,
        x_domain=x_domain,
        y_domain=y_domain,
        x_scale=x_scale,
        y_scale=y_scale,
        pad=(56.0 * k, (38.0 if title else 18.0) * k, 46.0 * k, 46.0 * k),
        theme=scaled_th,
    )
    if draw_series:
        plot_px.render(im, series, progress=progress, title=title, x_ticks=x_ticks, y_ticks=y_ticks, x_fmt=x_fmt, y_fmt=y_fmt)
    else:
        plot_px.draw_axes(im, d, title=title, x_ticks=x_ticks, y_ticks=y_ticks, x_fmt=x_fmt, y_fmt=y_fmt)

    if cap_sp is not None:
        paste(im, cap_sp, pad * k, (h + top_h + 4) * k)

    spr = with_shadow(from_pil(im, s), 14, 0.52)

    def _px_to_local(px_x: float, px_y: float) -> tuple[float, float]:
        return (px_x / k - w / 2.0, px_y / k - total_h / 2.0)

    def _uv(u: float, v: float) -> tuple[float, float]:
        return _px_to_local(*plot_px.uv(u, v))

    def _data_xy(xv: float, yv: float) -> tuple[float, float]:
        return _px_to_local(*plot_px.data_xy(xv, yv))

    def _stroke_points(points, ox: float = 0.0, oy: float = 0.0, rot: float = 0.0, progress: float = 1.0):
        M = T(ox, oy) @ R(rot)
        return [xf(M, *_px_to_local(px, py)) for px, py in plot_px.polyline(points, progress=progress)]

    spr.plot = plot_px
    spr.uv = _uv
    spr.data_xy = _data_xy
    spr.stroke_points = _stroke_points
    return spr
