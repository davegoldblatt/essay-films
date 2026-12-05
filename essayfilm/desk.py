"""The desk: one ready-made world for an essay film. A wooden desk seen from above, lit by a lamp and a window.

Subclass Desk, write build(), and use:
    cap / capx / hold      the timeline: captions and silent beats (from engine.Scene)
    mv                     slide or drop a sprite onto the desk; it is baked into the desk when it lands
    still                  hold a sprite in place without baking it
    write                  handwriting, revealed stroke by stroke under a pencil, pen, marker or crayon
    stroke                 a drawn line, circle or arrow (engine.Stroke)
    stamp                  a rubber stamp, with the thump
    key                    camera keyframes: (time, centre x, centre y, zoom)
    tod, lamp_gain, blinds the light: time of day from 0 (night, lamp) to 1 (morning, lamp off)
Each of these logs its own sound event, so the foley follows the picture without extra work."""
import os, bisect
from .engine import *
from . import props as P

os.makedirs(ROOT + '/work', exist_ok=True)
MPATH = ROOT + '/work/master_wood2.npy'
_master = None


def master():
    global _master
    if _master is None:
        if os.path.exists(MPATH):
            _master = np.load(MPATH)
        else:
            pl = Plate(-2800, -1600, 2800, 1600, 1.0)
            wood(pl, 7)
            _master = pl.img
            tmp = MPATH + '.%d.tmp.npy' % os.getpid()      # write then rename: two render workers may get here at once
            np.save(tmp, _master)
            os.replace(tmp, MPATH)
    return _master


def refl(i, n):
    i = np.mod(i, 2 * n)
    return np.where(i >= n, 2 * n - 1 - i, i)


def desk_plate(x0, y0, x1, y1, d=1.0):
    pl = Plate(x0, y0, x1, y1, d)
    m = master()
    mh, mw = m.shape[:2]
    xs = refl(np.arange(int(x0), int(x1)) + mw // 2, mw)
    ys = refl(np.arange(int(y0), int(y1)) + mh // 2, mh)
    crop = m[np.ix_(ys, xs)]
    hh, ww = pl.img.shape[:2]
    if d != 1.0:
        crop = cv2.resize(crop, (ww, hh), interpolation=cv2.INTER_AREA)
    pl.img[:] = crop[:hh, :ww]
    return pl


def surface_plate(kind, x0, y0, x1, y1, d=1.0):
    """Non-wood world surfaces (`paper`, `slate`, `blueprint`, `ledger`) for high-variance scenes."""
    if kind == 'wood':
        return desk_plate(x0, y0, x1, y1, d)
    pl = Plate(x0, y0, x1, y1, d)
    hh, ww = pl.img.shape[:2]
    rng = np.random.default_rng(crc(('surface', kind)))
    grain = (noise(ww, hh, max(4, ww // 180), max(4, hh // 180), rng) - 0.5) * 10.0
    fine = (rng.random((hh, ww), dtype=np.float32) - 0.5) * 5.0
    tones = {
        'paper': (241, 237, 228),
        'slate': (24, 26, 30),
        'blueprint': (18, 44, 78),
        'ledger': (236, 232, 218),
    }
    base = np.array(tones.get(kind, (30, 30, 32)), dtype=np.float32)
    img = np.clip(base[None, None, :] + grain[..., None] + fine[..., None], 0, 255).astype(np.uint8)
    if kind == 'blueprint':
        step_minor = max(8, int(round(80 * d)))
        step_major = step_minor * 4
        wx0, wy0 = int(round(-x0 * d)), int(round(-y0 * d))
        for x in range(wx0 % step_minor, ww, step_minor):
            col = (44, 84, 132) if ((x - wx0) % step_major == 0) else (27, 59, 98)
            img[:, x:min(ww, x + 1)] = col
        for y in range(wy0 % step_minor, hh, step_minor):
            col = (44, 84, 132) if ((y - wy0) % step_major == 0) else (27, 59, 98)
            img[y:min(hh, y + 1), :] = col
    elif kind == 'ledger':
        step = max(10, int(round(64 * d)))
        wy0 = int(round(-y0 * d))
        for y in range(wy0 % step, hh, step):
            img[y:min(hh, y + 1), :] = (196, 206, 214)
        mx = int(round((-x0 - 520) * d))
        if 0 <= mx < ww - 2:
            img[:, mx:mx + 2] = (212, 142, 136)
    pl.img[:] = img
    return pl


def daylight(tod, lamp=1.0, at=(0, -60), r=(1150, 800), blinds=None):
    n = np.array([[0.21, 0.22, 0.30], [0.94, 0.79, 0.59]])
    d = np.array([[0.50, 0.49, 0.56], [0.80, 0.64, 0.46]])
    m = np.array([[0.97, 0.93, 0.85], [0.16, 0.13, 0.08]])
    a = n + (d - n) * (tod / 0.5) if tod < 0.5 else d + (m - d) * ((tod - 0.5) / 0.5)
    L = dict(amb=tuple(np.round(a[0], 3)), lamps=[(at[0], at[1], r[0], r[1], tuple(np.round(a[1] * lamp, 3)))],
             vign=round(lerp(0.44, 0.22, tod), 3))
    if blinds:
        L['blinds'] = blinds
    return L


_tools = {}


def tool(kind):
    if kind not in _tools:
        _tools[kind] = P.tool(kind, 1.3)
    return _tools[kind]


_st = []


def stamp_tool():
    if not _st:
        _st.append(P.stamp_tool(1.0))
    return _st[0]


def _p(p):
    p = list(p)
    return p + [0, 1][len(p) - 2:]


def loc(ox, oy, rot, lx, ly):
    return xf(T(ox, oy) @ R(rot), lx, ly)


_digits = {}


def draw_num(fr, s, xr, y, size=64, color=(244, 239, 230), key='mono_b', op=1.0):
    """right-aligned monospaced string in screen space"""
    adv = font(key, size).getlength('0')
    x = xr
    for ch in reversed(s):
        k = (ch, size, color, key)
        if k not in _digits:
            sp = text(ch, key, size, color, anchor='tl')
            sp.sh = shadow_of(sp, 4.0, 0.9)
            _digits[k] = sp
        x -= adv
        place(fr, IDENT, _digits[k], x, y, op=op, shoff=(0, 3))
    return x


class Desk(Scene):
    tod = 0.0
    lamp_at = (0, -60)
    lamp_r = (1150, 800)
    fin = 0.4
    fout = 0.0
    rect = (-1300, -800, 1300, 800)
    dens = 1.0
    surface = 'wood'
    blinds = None

    def pre(self):
        self.live = []
        self.keys = []
        self.shakes = []
        self.actions = []
        self.plate = desk_plate(*self.rect, self.dens) if self.surface == 'wood' else surface_plate(self.surface, *self.rect, self.dens)

    # ----- camera -----
    def key(self, t, cx, cy, z):
        self.keys.append((t, cx, cy, z))

    def point(self, t_cap, cx, cy, z=None, lead=0.35, dur=0.55):
        """Point the camera at (cx, cy) half a beat before `t_cap` so the eye arrives before the caption."""
        prev = self.keys[-1] if self.keys else (0.0, 0.0, 0.0, 1.0)
        t0 = max(prev[0] + 0.05, t_cap - lead)
        if t0 > prev[0] + 0.08:
            self.keys.append((t0, prev[1], prev[2], prev[3]))
        self.keys.append((t0 + dur, cx, cy, prev[3] if z is None else z))

    def breath(self, key, dur=1.4):
        """A quiet aspect-to-aspect hold with no new caption, giving dense sequences room to land."""
        return self.hold(key, dur)

    def asset(self, filename):
        """Path to an extracted essay image (`films/<film>/assets/<filename>`)."""
        import inspect
        mod_file = inspect.getfile(self.__class__)
        return os.path.join(os.path.dirname(os.path.abspath(mod_file)), 'assets', filename)

    def camera(self, t):
        ks = self.keys
        if not ks:
            cx, cy, z = 0, 0, 1
        elif t <= ks[0][0]:
            cx, cy, z = ks[0][1:]
        elif t >= ks[-1][0]:
            cx, cy, z = ks[-1][1:]
        else:
            i = bisect.bisect_right([k[0] for k in ks], t) - 1
            a, b = ks[i], ks[i + 1]
            e = ss(seg(t, a[0], b[0]))
            cx, cy = lerp(a[1], b[1], e), lerp(a[2], b[2], e)
            z = math.exp(lerp(math.log(a[3]), math.log(b[3]), e))
        cx += (math.sin(t * 0.37 + 1.3) * 5 + math.sin(t * 0.83) * 2) / z
        cy += math.sin(t * 0.29 + 0.4) * 4 / z
        for (t0, amp) in self.shakes:
            if t0 <= t < t0 + 0.5:
                k = amp * math.exp(-(t - t0) * 13) / z
                cx += k * math.sin((t - t0) * 83)
                cy += k * math.cos((t - t0) * 71)
        return cam(cx, cy, z, 0)

    # ----- light -----
    def tod_at(self, t):
        return self.tod

    def lamp_gain(self, t):
        return 1.0

    def light(self, t):
        L = daylight(round(self.tod_at(t), 3), round(self.lamp_gain(t), 3), self.lamp_at, self.lamp_r, self.blinds_at(t))
        g = 1.0
        if self.fin:
            g = min(g, seg(t, 0, self.fin))
        if self.fout:
            g = min(g, 1 - seg(t, self.dur - self.fout, self.dur))
        L['gain'] = round(g, 3)
        cd = 0.0
        for (a, b, _) in self.caps:
            if a - 0.5 < t < b + 0.5:
                cd = max(cd, min(seg(t, a - 0.45, a), 1 - seg(t, b, b + 0.45)))
        L['cap'] = round(0.12 + 0.5 * cd, 2)
        return L

    def blinds_at(self, t):
        return self.blinds

    def draw(self, fr, C, t):
        for fn in self.live:
            fn(fr, C, t)

    # ----- things on the desk -----
    def bake(self, t, spr, x, y, rot=0, sc=1, sh=True):
        self.at(t, lambda pl: place(pl.img, pl.M, spr, x, y, rot, sc, sh=sh))

    def mv(self, spr, t0, dur, a, b, bake=True, lift=1.0, ease=eo, until=None, snd='paper', fade=0.0, vol=1.0):
        a, b = _p(a), _p(b)
        t1 = t0 + dur

        def fn(fr, C, t):
            if t < t0 or (until is not None and t >= until) or (t >= t1 and bake):
                return
            e = ease(seg(t, t0, t1))
            x, y, r, s = [lerp(a[i], b[i], e) for i in range(4)]
            l = (1 - e) * lift
            place(fr, C, spr, x, y, r, s, op=seg(t, t0, t0 + fade) if fade else 1.0,
                  shoff=(7 + 30 * l, 9 + 40 * l), shop=1 - 0.45 * min(1, l))
        self.live.append(fn)
        self.actions.append(dict(kind='mv', t0=float(t0), t1=float(t1), xy=(float(b[0]), float(b[1])), fg=bool(snd)))
        if bake:
            self.bake(t1, spr, b[0], b[1], b[2], b[3])
        if snd:
            self.snd(t1 - 0.04, snd, vol=vol)

    def drop(self, spr, t0, x, y, rot=0, sc=1.0, dur=0.34, height=48, lift=1.25, shake=4, bake=True, snd='paper', vol=1.0):
        """Gravity drop: accelerates into contact (`ei`) with optional micro-shake on impact."""
        self.mv(spr, t0, dur, (x, y - height, rot - 4, sc * 1.18), (x, y, rot, sc),
                bake=bake, lift=lift, ease=lambda v: ei(v, 2), snd=snd, fade=0.08, vol=vol)
        if shake:
            self.shakes.append((t0 + dur, shake))

    def still(self, spr, x, y, rot=0, sc=1, t0=-1, until=None):
        def fn(fr, C, t):
            if t >= t0 and (until is None or t < until):
                place(fr, C, spr, x, y, rot, sc)
        self.live.append(fn)

    def _tool(self, fr, C, kind, tip, t, ang, op=1.0):
        tl = tool(kind)
        place(fr, C, tl, tip[0], tip[1], ang + 5 * math.sin(t * 11.0), 1.0, op=op, shoff=(16, 22), shop=0.8)

    def write(self, t0, dur, ht, x, y, rot=0, tool='pencil', bake=True, ang=-42, snd=True, vol=1.0):
        t1 = t0 + dur
        st = {'tip': (x, y)}

        def fn(fr, C, t):
            if t < t0:
                return
            if t < t1 or not bake:
                tip = ht.draw(fr, C, x, y, seg(t, t0, t1), rot)
                if tip:
                    st['tip'] = tip
            if t < t1 + 0.3:
                o = 1 - seg(t, t1, t1 + 0.3)
                tp = st['tip']
                self._tool(fr, C, tool, (tp[0] + (1 - o) * 60, tp[1] - (1 - o) * 40), t, ang, o * seg(t, t0 - 0.0, t0 + 0.12))
        self.live.append(fn)
        self.actions.append(dict(kind='write', t0=float(t0), t1=float(t1), xy=(float(x), float(y)), fg=bool(snd)))
        if bake:
            self.at(t1, lambda pl: ht.draw(pl.img, pl.M, x, y, 1.0, rot))
        if snd:
            self.snd(t0, 'write', dur=dur, kind=tool, vol=vol)

    def stroke(self, t0, dur, sk, tool='marker', bake=True, ang=-42, snd=True, ease=None, vol=1.0):
        t1 = t0 + dur

        def fn(fr, C, t):
            if t < t0:
                return
            f = seg(t, t0, t1)
            if ease:
                f = ease(f)
            if t < t1 or not bake:
                sk.draw(fr, C, f)
            if tool and t < t1 + 0.3:
                o = 1 - seg(t, t1, t1 + 0.3)
                tp = sk.tip(f)
                self._tool(fr, C, tool, (tp[0] + (1 - o) * 60, tp[1] - (1 - o) * 40), t, ang, o * seg(t, t0, t0 + 0.12))
        self.live.append(fn)
        mid = sk.tip(0.5)
        self.actions.append(dict(kind='stroke', t0=float(t0), t1=float(t1), xy=(float(mid[0]), float(mid[1])), fg=bool(snd)))
        if bake:
            self.at(t1, lambda pl: sk.draw(pl.img, pl.M, 1.0))
        if snd:
            self.snd(t0, 'write', dur=dur, kind=tool or 'pencil', vol=vol, cont=1)

    def stamp(self, t, mark, x, y, rot=-6, bake=True, shake=7, sc=1.0, snd=True):
        if bake:
            self.bake(t, mark, x, y, rot, sc, sh=False)
        self.shakes.append((t, shake))
        self.actions.append(dict(kind='stamp', t0=float(t - 0.30), t1=float(t + 0.15), xy=(float(x), float(y)), fg=bool(snd)))
        if snd:
            self.snd(t, 'stamp')
        tl = stamp_tool()

        def fn(fr, C, tt):
            if not bake and tt >= t:
                place(fr, C, mark, x, y, rot, sc, sh=False)
            if t - 0.30 <= tt < t + 0.55:
                if tt < t:
                    e = ei(seg(tt, t - 0.30, t), 2)
                    s, op = lerp(1.8, 1.0, e), seg(tt, t - 0.30, t - 0.2)
                elif tt < t + 0.15:
                    s, op = 1.0, 1.0
                else:
                    e = eo(seg(tt, t + 0.15, t + 0.55))
                    s, op = lerp(1.0, 1.7, e), 1 - e
                place(fr, C, tl, x + 14, y + 8, rot + 9, s, op=op, shoff=(10 + 70 * (s - 1), 14 + 90 * (s - 1)))
        self.live.append(fn)
