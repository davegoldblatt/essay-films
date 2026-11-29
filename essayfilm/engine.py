"""Tiny 2D film engine: world-space sprites, a camera, baked plates, light, captions, a HUD, an encoder pipe.
Nothing in here knows about any particular film.
Frames are uint8 RGB at output size. Sprites are premultiplied RGBA uint8."""
import math, os, subprocess, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)
W, H, FPS = 1920, 1080, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = ROOT + '/fonts/'
LM = FD
FONTS = {
    'serif': FD + 'Newsreader-Medium.ttf', 'serif_i': FD + 'Newsreader-MediumItalic.ttf',
    'serif_r': FD + 'Newsreader-Regular.ttf', 'serif_ri': FD + 'Newsreader-Italic.ttf',
    'serif_b': FD + 'Newsreader-Bold.ttf', 'serif_bi': FD + 'Newsreader-BoldItalic.ttf',
    'mono': FD + 'JBMono-Medium.ttf', 'mono_b': FD + 'JBMono-Bold.ttf', 'mono_r': FD + 'JBMono-Regular.ttf',
    'disp': FD + 'Anton-Regular.ttf',
    'marker': FD + 'Marker.ttf', 'hand': FD + 'Caveat-SemiBold.ttf', 'hand_b': FD + 'Caveat-Bold.ttf',
    'kid': FD + 'Gochi.ttf', 'type': FD + 'SpecialElite.ttf',
    'tex': LM + 'lmroman10-regular.otf', 'tex_b': LM + 'lmroman10-bold.otf', 'tex_i': LM + 'lmroman10-italic.otf',
    'texs_b': LM + 'lmsans10-bold.otf',
    'sym': FD + 'DejaVuSans-Bold.ttf',
}
_fc = {}


def font(key, size):
    k = (key, round(float(size), 2))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONTS[key], k[1])
    return _fc[k]


def crc(s):
    return zlib.crc32(str(s).encode())


# ---------- easing ----------
def cl(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def seg(t, a, b):
    return cl((t - a) / (b - a)) if b != a else (1.0 if t >= a else 0.0)


def ss(x):
    x = cl(x)
    return x * x * (3 - 2 * x)


def eo(x, p=3):
    x = cl(x)
    return 1 - (1 - x) ** p


def ei(x, p=3):
    return cl(x) ** p


def eio(x):
    x = cl(x)
    return 4 * x * x * x if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def back(x, k=1.7):
    x = cl(x) - 1
    return 1 + (k + 1) * x * x * x + k * x * x


def lerp(a, b, t):
    return a + (b - a) * t


# ---------- matrices ----------
def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1.]])


def S(sx, sy=None):
    sy = sx if sy is None else sy
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1.]])


def R(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])


def cam(cx, cy, zoom=1.0, rot=0.0):
    return T(W / 2, H / 2) @ S(zoom) @ R(-rot) @ T(-cx, -cy)


IDENT = np.eye(3)


def xf(M, x, y):
    return (M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2])


def zoom_of(M):
    return math.sqrt(abs(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]))


# ---------- sprites ----------
class Sprite:
    def __init__(self, a, ax=None, ay=None, s=1.0):
        self.a = np.ascontiguousarray(a)
        h, w = self.a.shape[:2]
        self.ax = w / 2 if ax is None else ax
        self.ay = h / 2 if ay is None else ay
        self.s = s
        self._m = [self.a]
        self.sh = None

    @property
    def w(self):
        return self.a.shape[1] / self.s

    @property
    def h(self):
        return self.a.shape[0] / self.s

    def mip(self, l):
        while len(self._m) <= l:
            p = self._m[-1]
            hh, ww = max(1, p.shape[0] // 2), max(1, p.shape[1] // 2)
            self._m.append(cv2.resize(p, (ww, hh), interpolation=cv2.INTER_AREA))
        return self._m[l]


def from_pil(im, s=1.0, ax=None, ay=None):
    arr = np.asarray(im.convert('RGBA')).astype(np.uint16)
    arr[..., :3] = arr[..., :3] * arr[..., 3:4] // 255
    return Sprite(arr.astype(np.uint8), ax, ay, s)


def from_rgb(rgb, s=1.0, ax=None, ay=None):
    a = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])
    return Sprite(a, ax, ay, s)


def shadow_of(spr, blur=10.0, op=0.5):
    """blur in world units"""
    b = max(0.6, blur * spr.s)
    a = spr.a[..., 3]
    pad = int(b * 3) + 2
    a2 = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    a2 = cv2.GaussianBlur(a2, (0, 0), b)
    a2 = (a2.astype(np.float32) * op).astype(np.uint8)
    out = np.zeros(a2.shape + (4,), np.uint8)
    out[..., 3] = a2
    return Sprite(out, spr.ax + pad, spr.ay + pad, spr.s)


def with_shadow(spr, blur=10.0, op=0.5):
    spr.sh = shadow_of(spr, blur, op)
    return spr


def _comp(roi, warp, op=1.0, add=False):
    if op < 0.999:
        warp = cv2.convertScaleAbs(warp, alpha=float(op))
    rgb = cv2.cvtColor(warp, cv2.COLOR_RGBA2RGB)
    if add:
        roi[:] = cv2.add(np.ascontiguousarray(roi), rgb)
        return
    inv = cv2.bitwise_not(warp[..., 3])
    inv3 = cv2.merge((inv, inv, inv))
    out = cv2.multiply(np.ascontiguousarray(roi), inv3, scale=1 / 255.0)
    cv2.add(out, rgb, dst=out)
    roi[:] = out


def blit(dst, src, M, op=1.0, add=False):
    if op <= 0.004:
        return
    h, w = src.shape[:2]
    Hd, Wd = dst.shape[:2]
    xs = (M[0, 2], M[0, 0] * w + M[0, 2], M[0, 0] * w + M[0, 1] * h + M[0, 2], M[0, 1] * h + M[0, 2])
    ys = (M[1, 2], M[1, 0] * w + M[1, 2], M[1, 0] * w + M[1, 1] * h + M[1, 2], M[1, 1] * h + M[1, 2])
    x0 = int(max(0, math.floor(min(xs)))); x1 = int(min(Wd, math.ceil(max(xs)) + 1))
    y0 = int(max(0, math.floor(min(ys)))); y1 = int(min(Hd, math.ceil(max(ys)) + 1))
    if x1 <= x0 or y1 <= y0:
        return
    M2 = M[:2].copy()
    M2[0, 2] -= x0
    M2[1, 2] -= y0
    warp = cv2.warpAffine(src, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    _comp(dst[y0:y1, x0:x1], warp, op, add)


def put(dst, spr, M, op=1.0, add=False):
    a = spr.a
    sc = zoom_of(M)
    lvl = 0
    while sc < 0.55 and lvl < 5 and min(a.shape[:2]) > 8:
        lvl += 1
        a = spr.mip(lvl)
        sc *= 2
    if lvl:
        M = M @ S(spr.a.shape[1] / a.shape[1], spr.a.shape[0] / a.shape[0])
    blit(dst, a, M, op, add)


def put_quad(dst, src, quad, op=1.0):
    """src: premult RGBA array; quad: 4x2 dst points for corners TL,TR,BR,BL"""
    if op <= 0.004:
        return
    h, w = src.shape[:2]
    Hd, Wd = dst.shape[:2]
    q = np.asarray(quad, np.float32)
    x0 = int(max(0, math.floor(q[:, 0].min()))); x1 = int(min(Wd, math.ceil(q[:, 0].max()) + 1))
    y0 = int(max(0, math.floor(q[:, 1].min()))); y1 = int(min(Hd, math.ceil(q[:, 1].max()) + 1))
    if x1 <= x0 or y1 <= y0:
        return
    srcp = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    P = cv2.getPerspectiveTransform(srcp, q - np.array([x0, y0], np.float32))
    warp = cv2.warpPerspective(src, P, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    _comp(dst[y0:y1, x0:x1], warp, op)


def spr_mat(spr, x, y, rot=0.0, sc=1.0, scy=None):
    return T(x, y) @ R(rot) @ S(sc / spr.s, (sc if scy is None else scy) / spr.s) @ T(-spr.ax, -spr.ay)


def place(dst, C, spr, x, y, rot=0.0, sc=1.0, op=1.0, sh=True, shoff=(7, 9), shop=1.0, add=False):
    if op <= 0.004:
        return
    if sh and spr.sh is not None:
        put(dst, spr.sh, C @ spr_mat(spr.sh, x + shoff[0], y + shoff[1], rot, sc), op * shop)
    put(dst, spr, C @ spr_mat(spr, x, y, rot, sc), op, add)


# ---------- text ----------
def _wrap(words, measure, maxw):
    lines, cur, curw = [], [], 0.0
    space = measure(' ')
    for wd in words:
        ww = measure(wd)
        if cur and maxw and curw + space + ww > maxw:
            lines.append(cur)
            cur, curw = [wd], ww
        else:
            curw = curw + (space if cur else 0) + ww
            cur.append(wd)
    if cur:
        lines.append(cur)
    return lines


_cm = {}


def _has(key, ch):
    if key not in _cm:
        from fontTools.ttLib import TTFont
        _cm[key] = set(TTFont(FONTS[key], lazy=True).getBestCmap().keys())
    return ord(ch) in _cm[key]


def _fb(key, l):
    return any(ord(c) > 255 and not _has(key, c) for c in l)


def text(txt, key='serif', size=40, color=(20, 20, 24), maxw=None, align='l', lead=1.22, s=1.0,
         anchor='tl', track=0.0, alpha=255):
    f = font(key, size * s)
    pad = int(size * s * 0.35) + 2
    out = []
    for para in txt.split('\n'):
        if maxw:
            for ln in _wrap(para.split(' '), lambda z: f.getlength(z) + track * s * len(z), maxw * s):
                out.append(' '.join(ln))
        else:
            out.append(para)
    widths = [f.getlength(l) + track * s * len(l) for l in out]
    lh = size * s * lead
    tw = max(widths + [1])
    im = Image.new('RGBA', (int(tw + 2 * pad), int(lh * len(out) + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(out):
        x = pad + (0 if align == 'l' else (tw - widths[i]) / 2 if align == 'c' else tw - widths[i])
        y = pad + i * lh
        if track or _fb(key, l):
            for ch in l:
                if ord(ch) > 255 and not _has(key, ch):
                    f2 = font('sym', size * s * 0.86)
                    d.text((x, y + size * s * 0.08), ch, font=f2, fill=tuple(color) + (alpha,))
                    x += f.getlength('n') * 1.25 + track * s
                    continue
                d.text((x, y), ch, font=f, fill=tuple(color) + (alpha,))
                x += f.getlength(ch) + track * s
        else:
            d.text((x, y), l, font=f, fill=tuple(color) + (alpha,))
    wpx, hpx = im.size
    ax = {'l': pad, 'c': wpx / 2, 'r': wpx - pad}[anchor[1]] if len(anchor) > 1 else wpx / 2
    ay = {'t': pad, 'c': hpx / 2, 'm': hpx / 2, 'b': hpx - pad}[anchor[0]]
    sp = from_pil(im, s, ax, ay)
    sp.lines = out
    sp.lh = lh / s
    sp.tw = tw / s
    sp.lw = [w_ / s for w_ in widths]
    sp.pad = pad / s
    return sp


def rich(txt, size=46, color=(244, 239, 230), maxw=1500, lead=1.3, base='serif', ital='serif_i', s=1.0, align='c'):
    """*italic* spans. Returns sprite anchored at centre-top."""
    fb, fi = font(base, size * s), font(ital, size * s)
    toks = []
    it = False
    for part in txt.split('*'):
        for wd in part.split(' '):
            if wd != '':
                toks.append((wd, it))
        it = not it
    sp = fb.getlength(' ')
    lines, cur, curw = [], [], 0.0
    for wd, i in toks:
        ww = (fi if i else fb).getlength(wd)
        if cur and curw + sp + ww > maxw * s:
            lines.append((cur, curw))
            cur, curw = [(wd, i, ww)], ww
        else:
            curw += (sp if cur else 0) + ww
            cur.append((wd, i, ww))
    if cur:
        lines.append((cur, curw))
    # balance two-line captions
    if len(lines) == 2 and align == 'c':
        allw = lines[0][0] + lines[1][0]
        best, bi = 1e9, len(lines[0][0])
        for k in range(1, len(allw)):
            a_ = sum(w_ for _, _, w_ in allw[:k]) + sp * (k - 1)
            b_ = sum(w_ for _, _, w_ in allw[k:]) + sp * (len(allw) - k - 1)
            if max(a_, b_) <= maxw * s and abs(a_ - b_) < best:
                best, bi = abs(a_ - b_), k
        l0, l1 = allw[:bi], allw[bi:]
        lines = [(l0, sum(w_ for _, _, w_ in l0) + sp * (len(l0) - 1)),
                 (l1, sum(w_ for _, _, w_ in l1) + sp * (len(l1) - 1))]
    lh = size * s * lead
    pad = int(size * s * 0.4)
    tw = max(w_ for _, w_ in lines)
    im = Image.new('RGBA', (int(tw + 2 * pad), int(lh * len(lines) + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for li, (ws, lw_) in enumerate(lines):
        x = pad + ((tw - lw_) / 2 if align == 'c' else 0)
        for wd, i, ww in ws:
            d.text((x, pad + li * lh), wd, font=fi if i else fb, fill=tuple(color) + (255,))
            x += ww + sp
    out = from_pil(im, s, im.size[0] / 2 if align == 'c' else pad, pad)
    out.nlines = len(lines)
    return out


# ---------- strokes (hand-drawn vector paths) ----------
def wobble(pts, amp, seed):
    rng = np.random.default_rng(seed)
    n = len(pts)
    k = max(3, n // 7)
    nz = rng.normal(0, 1, (k, 2))
    xi = np.linspace(0, k - 1, n)
    out = np.empty((n, 2))
    for c in range(2):
        out[:, c] = np.interp(xi, np.arange(k), nz[:, c])
    return np.asarray(pts, float) + out * amp


def p_line(x0, y0, x1, y1, n=40, amp=2.0, seed=1):
    t = np.linspace(0, 1, n)[:, None]
    return wobble(np.array([[x0, y0]]) * (1 - t) + np.array([[x1, y1]]) * t, amp, seed)


def p_ellipse(cx, cy, rx, ry, turns=1.12, n=110, amp=4.0, seed=1, start=-2.2):
    a = start + np.linspace(0, turns * 2 * math.pi, n)
    grow = np.linspace(1.0, 1.06, n)
    pts = np.stack([cx + np.cos(a) * rx * grow, cy + np.sin(a) * ry * grow], 1)
    return wobble(pts, amp, seed)


def p_arc(x0, y0, x1, y1, lift, n=60, amp=2.0, seed=1):
    t = np.linspace(0, 1, n)
    x = x0 + (x1 - x0) * t
    y = y0 + (y1 - y0) * t - lift * 4 * t * (1 - t)
    return wobble(np.stack([x, y], 1), amp, seed)


def p_poly(pts, n_per=24, amp=2.0, seed=1):
    out = []
    for i in range(len(pts) - 1):
        t = np.linspace(0, 1, n_per, endpoint=(i == len(pts) - 2))[:, None]
        out.append(np.array([pts[i]]) * (1 - t) + np.array([pts[i + 1]]) * t)
    return wobble(np.vstack(out), amp, seed)


def path_len(p):
    return float(np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1)).sum())


class Stroke:
    """a list of polylines drawn one after another"""

    def __init__(self, paths, color=(196, 40, 30), width=9.0, alpha=1.0):
        self.paths = [np.asarray(p, float) for p in paths]
        self.color, self.width, self.alpha = color, width, alpha
        L = [max(1e-6, path_len(p)) for p in self.paths]
        self.cum = np.concatenate([[0], np.cumsum(L)]) / sum(L)

    def tip(self, frac):
        frac = cl(frac, 0, 1)
        for i, p in enumerate(self.paths):
            a, b = self.cum[i], self.cum[i + 1]
            if frac <= b or i == len(self.paths) - 1:
                f = cl((frac - a) / (b - a))
                k = f * (len(p) - 1)
                j = int(min(len(p) - 2, math.floor(k)))
                r = k - j
                return tuple(p[j] * (1 - r) + p[j + 1] * r)

    def draw(self, dst, C, frac=1.0, wscale=1.0):
        if frac <= 0:
            return
        z = zoom_of(C)
        th = max(1, int(round(self.width * z * wscale)))
        polys = []
        for i, p in enumerate(self.paths):
            a, b = self.cum[i], self.cum[i + 1]
            if frac <= a:
                break
            f = cl((frac - a) / (b - a))
            n = max(2, int(math.ceil(f * (len(p) - 1))) + 1)
            q = p[:n].copy()
            if n < len(p) or f < 1:
                k = f * (len(p) - 1)
                j = int(min(len(p) - 2, math.floor(k)))
                r = k - j
                q[-1] = p[j] * (1 - r) + p[j + 1] * r
            sx = C[0, 0] * q[:, 0] + C[0, 1] * q[:, 1] + C[0, 2]
            sy = C[1, 0] * q[:, 0] + C[1, 1] * q[:, 1] + C[1, 2]
            polys.append(np.round(np.stack([sx, sy], 1) * 16).astype(np.int32))
        if not polys:
            return
        if self.alpha >= 0.99:
            cv2.polylines(dst, polys, False, self.color, th, cv2.LINE_AA, 4)
        else:
            allp = np.vstack(polys) // 16
            x0 = max(0, int(allp[:, 0].min()) - th - 2); x1 = min(dst.shape[1], int(allp[:, 0].max()) + th + 3)
            y0 = max(0, int(allp[:, 1].min()) - th - 2); y1 = min(dst.shape[0], int(allp[:, 1].max()) + th + 3)
            if x1 <= x0 or y1 <= y0:
                return
            roi = np.ascontiguousarray(dst[y0:y1, x0:x1])
            ov = roi.copy()
            off = np.array([x0 * 16, y0 * 16], np.int32)
            cv2.polylines(ov, [p - off for p in polys], False, self.color, th, cv2.LINE_AA, 4)
            dst[y0:y1, x0:x1] = cv2.addWeighted(ov, self.alpha, roi, 1 - self.alpha, 0)


class HandText:
    """text that writes itself left to right, line by line"""

    def __init__(self, txt, key='hand', size=48, color=(60, 60, 66), maxw=None, lead=1.05, s=1.0, jitter=0.0, seed=0):
        base = text(txt, key, size, color, maxw=maxw, lead=lead, s=s)
        self.lines = []
        rng = np.random.default_rng(seed)
        tot = 0
        for i, l in enumerate(base.lines):
            sp = text(l, key, size, color, s=s)
            self.lines.append((sp, 0.0, i * base.lh + (rng.normal(0, jitter) if jitter else 0), max(1, len(l))))
            tot += max(1, len(l))
        self.tot = tot
        self.h = base.lh * len(base.lines)
        self.w = base.tw
        self.size = size

    def draw(self, dst, C, x, y, frac, rot=0.0, op=1.0):
        """returns world position of the writing tip (or None when done / not started)"""
        if frac <= 0:
            return None
        done = frac * self.tot
        tip = None
        acc = 0
        Mr = T(x, y) @ R(rot)
        for sp, lx, ly, n in self.lines:
            f = cl((done - acc) / n)
            acc += n
            if f <= 0:
                break
            a = sp.a
            wpx = a.shape[1]
            cut = int(min(wpx, sp.ax + (wpx - 2 * sp.ax) * f + 3))
            if f < 1:
                sub = a[:, :cut].copy()
                fe = min(cut, int(10 * sp.s) + 1)
                ramp = np.linspace(1, 0, fe, dtype=np.float32)[None, :, None]
                sub[:, cut - fe:cut] = (sub[:, cut - fe:cut] * ramp).astype(np.uint8)
                tipx = lx + (cut / sp.s - sp.ax / sp.s)
                tip = xf(Mr, tipx, ly + self.size * 0.62)
            else:
                sub = a
            M = C @ Mr @ T(lx, ly) @ S(1 / sp.s) @ T(-sp.ax, -sp.ay)
            blit(dst, sub, M, op)
        return tip if frac < 1 else None


# ---------- plate / light ----------
class Plate:
    def __init__(self, x0, y0, x1, y1, d=1.0):
        self.d = d
        self.M = S(d) @ T(-x0, -y0)
        self.Mi = np.linalg.inv(self.M)
        self.img = np.zeros((int(round((y1 - y0) * d)), int(round((x1 - x0) * d)), 3), np.uint8)
        self.rect = (x0, y0, x1, y1)

    def to_screen(self, C):
        M = C @ self.Mi
        return cv2.warpAffine(self.img, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def noise(w, h, gw, gh, rng, interp=cv2.INTER_CUBIC):
    return cv2.resize(rng.random((max(2, gh), max(2, gw)), dtype=np.float32), (w, h), interpolation=interp)


def wood(plate, seed=7, tone=1.0):
    """dark walnut, grain along x, evaluated in world coordinates"""
    hpx, wpx = plate.img.shape[:2]
    d = plate.d
    x0, y0, x1, y1 = plate.rect
    rng = np.random.default_rng(seed)
    yy = (np.arange(hpx, dtype=np.float32) / d + y0)[:, None]
    ww, hh = (x1 - x0), (y1 - y0)
    warp = noise(wpx, hpx, int(ww / 1500) + 2, int(hh / 420) + 2, rng) * 120 + noise(wpx, hpx, int(ww / 520) + 2, int(hh / 160) + 2, rng) * 26
    rings = np.sin((yy + warp) * (2 * np.pi / 52.0))
    rings2 = np.sin((yy * 1.0 + warp * 1.9) * (2 * np.pi / 21.0))
    fiber = noise(wpx, hpx, int(ww / 340) + 2, int(hh / 2.6) + 2, rng) - 0.5
    fiber2 = noise(wpx, hpx, int(ww / 90) + 2, int(hh / 1.3) + 2, rng) - 0.5
    blot = noise(wpx, hpx, int(ww / 900) + 2, int(hh / 500) + 2, rng) - 0.5
    v = 0.46 + 0.075 * rings + 0.03 * rings2 + 0.30 * fiber + 0.24 * fiber2 + 0.12 * blot
    v = np.clip(v, 0, 1)
    v = v * v * (3 - 2 * v)
    c0 = np.array([31, 21, 16], np.float32) * tone
    c1 = np.array([92, 60, 39], np.float32) * tone
    img = c0 + (c1 - c0) * v[..., None]
    fine = (rng.random((hpx, wpx), dtype=np.float32) - 0.5) * 7
    img += fine[..., None]
    plate.img[:] = np.clip(img, 0, 255).astype(np.uint8)


_gx, _gy = np.meshgrid((np.arange(240, dtype=np.float32) + .5) * 8, (np.arange(135, dtype=np.float32) + .5) * 8)
_vr = ((_gx - W / 2) / (W / 2)) ** 2 + ((_gy - H / 2) / (H / 2)) ** 2
_capgrad = np.clip((_gy / H - 0.66) / 0.30, 0, 1)
_capgrad = _capgrad * _capgrad * (3 - 2 * _capgrad)


def light_map(C, L):
    """L: dict(amb=(r,g,b), lamps=[(x,y,rx,ry,(r,g,b))], blinds=(angle,period,duty,drift,(r,g,b),soft), vign, cap)"""
    Ci = np.linalg.inv(C)
    wx = Ci[0, 0] * _gx + Ci[0, 1] * _gy + Ci[0, 2]
    wy = Ci[1, 0] * _gx + Ci[1, 1] * _gy + Ci[1, 2]
    out = np.empty((135, 240, 3), np.float32)
    out[:] = L.get('amb', (1, 1, 1))
    for (x, y, rx, ry, col) in L.get('lamps', []):
        g = np.exp(-(((wx - x) / rx) ** 2 + ((wy - y) / ry) ** 2))
        out += g[..., None] * np.array(col, np.float32)
    b = L.get('blinds')
    if b:
        ang, per, duty, drift, col, soft = b
        u = (wx * math.cos(ang) + wy * math.sin(ang) + drift) / per
        f = np.abs((u % 1.0) - 0.5) * 2
        st = np.clip((f - (1 - duty)) / soft + 0.5, 0, 1)
        out += st[..., None] * np.array(col, np.float32)
    out *= (1 - L.get('vign', 0.3) * np.clip(_vr, 0, 2.2) ** 1.25)[..., None]
    out *= (1 - L.get('cap', 0.62) * _capgrad)[..., None]
    out *= L.get('gain', 1.0)
    l8 = np.clip(out * 128, 0, 255).astype(np.uint8)
    return cv2.resize(l8, (W, H), interpolation=cv2.INTER_LINEAR)


def apply_light(frame, lm):
    cv2.multiply(frame, lm, dst=frame, scale=1 / 128.0)


# ---------- scene base ----------
CAP_SIZE = 47
_cap_cache = {}


def cap_sprite(txt):
    if txt not in _cap_cache:
        sp = rich(txt, CAP_SIZE, maxw=1480)
        sp.sh = shadow_of(sp, 5.0, 0.95)
        _cap_cache[txt] = sp
    return _cap_cache[txt]


_hud_cache = {}


def hud_sprite(txt, key='mono', size=25, color=(232, 226, 214), anchor='tl', track=1.5):
    k = (txt, key, size, color, anchor)
    if k not in _hud_cache:
        sp = text(txt, key, size, color, anchor=anchor, track=track)
        sp.sh = shadow_of(sp, 3.0, 0.8)
        _hud_cache[k] = sp
    return _hud_cache[k]


def read_time(txt):
    n = len(txt.replace('*', '').split())
    return max(2.2, 0.65 + n / 3.2)


JOIN = ('and', 'or', 'that', 'to', 'because', 'while', 'without', 'before', 'so', 'when', 'for', 'with', 'from', 'by', 'against', 'across')


def split_caption(t):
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
    return split_caption(' '.join(words[:i + 1])) + split_caption(' '.join(words[i + 1:]))


class Scene:
    name = 'scene'
    slug = ''                # top-left label, small caps mono. Empty for none.
    gauge_label = ''         # top-right readout: a small label over a big value. Empty label means no gauge.
    gauge = ''               # the value, as text
    gauge_on = True
    night = dict(amb=(0.30, 0.31, 0.38), vign=0.42)

    def __init__(self):
        self.caps = []       # (t0, t1, text)
        self.cue = {}        # named times
        self.events = []     # (t, fn(plate))
        self.sfx = []        # (t, name, kw)
        self._t = 0.0
        self.dur = 0.0
        self._ei = 0
        self._last = -1.0
        self.plate = None
        self._pristine = None
        self._lm_key = None
        self._lm = None
        self.pre()
        self.build()
        self.events.sort(key=lambda e: e[0])
        if self.plate is not None and self.events:
            self._pristine = self.plate.img.copy()

    def pre(self):
        pass

    # timeline building
    def cap(self, key, txt, dur=None, lead=0.0):
        self._t += lead
        d = dur if dur else read_time(txt)
        self.cue[key] = self._t
        self.cue[key + '_end'] = self._t + d
        self.caps.append((self._t, self._t + d - 0.14, txt))
        self._t += d
        self.dur = max(self.dur, self._t)
        return self.cue[key]

    def capx(self, key, txt):
        """cap(), but a caption too long for two lines is split into several. Returns the first one's start time."""
        ps = split_caption(txt)
        t0 = self.cap(key, ps[0])
        for k, p in enumerate(ps[1:]):
            self.cap('%s_%d' % (key, k), p)
        return t0

    def hold(self, key, dur):
        self.cue[key] = self._t
        self._t += dur
        self.cue[key + '_end'] = self._t
        self.dur = max(self.dur, self._t)
        return self.cue[key]

    def at(self, t, fn):
        self.events.append((t, fn))

    def snd(self, t, name, **kw):
        self.sfx.append((t, name, kw))

    # per-frame
    def _advance(self, t):
        if t < self._last and self._pristine is not None:
            self.plate.img[:] = self._pristine
            self._ei = 0
        while self._ei < len(self.events) and self.events[self._ei][0] <= t:
            self.events[self._ei][1](self.plate)
            self._ei += 1
        self._last = t

    def camera(self, t):
        return cam(0, 0, 1)

    def light(self, t):
        return dict(amb=(1, 1, 1))

    def draw(self, fr, C, t):
        pass

    def over(self, fr, t):
        pass

    def post(self, fr, t):
        return fr

    def frame(self, t):
        self._advance(t)
        C = self.camera(t)
        fr = self.plate.to_screen(C)
        self.draw(fr, C, t)
        L = self.light(t)
        key = (np.round(C, 3).tobytes(), repr(L))
        if key != self._lm_key:
            self._lm = light_map(C, L)
            self._lm_key = key
        apply_light(fr, self._lm)
        fr = self.post(fr, t)
        self.over(fr, t)
        self.captions(fr, t)
        self.hud(fr, t)
        return fr

    def captions(self, fr, t):
        for (a, b, txt) in self.caps:
            if a - 0.02 <= t <= b + 0.02:
                sp = cap_sprite(txt)
                op = min(seg(t, a, a + 0.22), 1 - seg(t, b - 0.18, b))
                rise = (1 - eo(seg(t, a, a + 0.3))) * 10
                y = H - 92 - sp.nlines * CAP_SIZE * 1.3 / 2 - 20 + rise
                place(fr, IDENT, sp, W / 2, y, op=op, shoff=(0, 3))

    def hud(self, fr, t):
        op = min(seg(t, 0.0, 0.5), 1.0) * 0.82
        if self.slug:
            place(fr, IDENT, hud_sprite(self.slug), 70, 56, op=op, shoff=(0, 2))
        if self.gauge_label and self.gauge_on:
            v = self.gauge_at(t)
            place(fr, IDENT, hud_sprite(self.gauge_label, 'mono', 19, (190, 186, 176), 'tr'), W - 70, 50, op=op * 0.9, shoff=(0, 2))
            col = (116, 232, 160) if v[1] else (232, 226, 214)
            place(fr, IDENT, hud_sprite(v[0], 'mono_b', 34, col, 'tr', 1.0), W - 70, 78, op=op, shoff=(0, 2))

    def gauge_at(self, t):
        """(text, highlighted) for the gauge at time t. Override to make the number move."""
        return (self.gauge, False)


# ---------- rendering ----------
def open_encoder(path):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-an', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-threads', '2',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', path]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def render_scene(scene, path):
    tmp = path.replace('.mp4', '.part.mp4')
    n = int(round(scene.dur * FPS))
    p = open_encoder(tmp)
    for i in range(n):
        p.stdin.write(scene.frame(i / FPS).tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc == 0:
        os.replace(tmp, path)
    return rc, n
