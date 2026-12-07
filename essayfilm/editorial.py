"""Film-agnostic editorial, optical-typography, animated-media, and diptych primitives.

Whereas `desk.py` models a physical 2D tabletop with a roaming camera (`SpatialWorld + Camera`),
`editorial.py` provides composable, palette-agnostic primitives for graphic, literary, and split-screen
essay films built directly on `engine.Scene`:

1. Optical Font Datum Geometry (`font_metrics`, `xheight_y`, `cap_center_y`, `strike_rect`):
   Replaces PIL top-left em-box guesswork with true typographic datum lines (`cap_top`, `x_top`, `x_mid`,
   `baseline`) measured from actual glyph outlines (`'H'` and `'x'`), plus native Hungarian `'ő'`/`'Ő'`
   diacritic synthesis and 2x-supersampled geometric symbols (`vec_neq`, `vec_check`, `vec_cross`).
2. Time-Indexed Animated Media (`GifClip`, `paste_gif`, `is_animated_image`):
   Decodes multi-frame `.gif`/`.webp` assets with variable per-frame durations once and binary-searches
   the exact frame at `t_elapsed % total_dur` so documentary animations actually move at 30 fps.
3. Three-Channel Orthogonal Diptych Grammar (`EditorialTheme`, `DiptychScene`, `draw_caesura_slide`,
   `draw_citation_rule`, `SAFE_STAGE_9X16`):
   Separates **Voice** (cumulative prose column + naked caesura title slides), **Witness** (contrapuntal
   visual stage without redundant parroted captions), and **Provenance** (unmarked Tufte footnote rule),
   parameterized by `EditorialTheme` so every film defines its own visual palette and proportions.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
import numpy as np
from PIL import Image, ImageDraw, ImageSequence

from . import engine as _eng
from .engine import CAP_SIZE, H, Scene, W, eo, font, from_pil, seg, shadow_of, ss

# 9:16 vertical short safe visual window (`x = 64..924, y = 376..956`), clearing top chrome,
# right-rail platform icons (`x > 924`), and lower title/caption bands (`y > 1000`).
SAFE_STAGE_9X16: tuple[int, int, int, int] = (64, 376, 924, 956)


def rgba(col: tuple[int, int, int], alpha: float = 255) -> tuple[int, int, int, int]:
    return (int(col[0]), int(col[1]), int(col[2]), int(max(0, min(255, round(alpha)))))


# ==============================================================================
# 1. Optical Font Datum Geometry & Diacritic-Safe Typography
# ==============================================================================

@dataclass(frozen=True)
class FontMetrics:
    """True optical datum offsets (in px relative to PIL `y_top`) for `(f_key, size)`."""
    cap_top: float
    x_top: float
    x_mid: float
    cap_mid: float
    baseline: float


_metrics_cache: dict[tuple[str, float], FontMetrics] = {}


def font_metrics(f_key: str = 'serif_b', size: float = 42) -> FontMetrics:
    k = (f_key, round(float(size), 2))
    if k not in _metrics_cache:
        f = font(f_key, size)
        hx0, hy0, hx1, hy1 = f.getbbox('H')
        xx0, xy0, xx1, xy1 = f.getbbox('x')
        _metrics_cache[k] = FontMetrics(
            cap_top=float(hy0),
            x_top=float(xy0),
            x_mid=0.5 * (xy0 + xy1),
            cap_mid=0.5 * (hy0 + hy1),
            baseline=float(hy1),
        )
    return _metrics_cache[k]


def xheight_y(y_top: float, f_key: str = 'serif_b', size: float = 42) -> float:
    """Exact optical x-height midpoint y-coordinate for strikethroughs, dashes, and inline axes."""
    return float(y_top) + font_metrics(f_key, size).x_mid


def cap_center_y(y_center: float, f_key: str = 'serif_b', size: float = 96) -> float:
    """Return the PIL `y_top` needed to place a capital/title line's optical center at `y_center`."""
    return float(y_center) - font_metrics(f_key, size).cap_mid


def strike_rect(
    d: ImageDraw.ImageDraw,
    x0: float,
    y_top: float,
    width: float,
    f_key: str = 'serif_b',
    size: float = 42,
    progress: float = 1.0,
    thickness: int = 4,
    pad_x: int = 4,
    fill: tuple[int, int, int] = (224, 60, 38),
    alpha: float = 235,
) -> None:
    """Draw an animated optical x-height strikethrough bar across `[x0 - pad_x, x0 + width + pad_x]`."""
    u = max(0.0, min(1.0, float(progress)))
    if u <= 0.01 or width <= 0:
        return
    sy = int(round(xheight_y(y_top, f_key, size)))
    half = max(1, thickness // 2)
    x_start = int(round(x0 - pad_x))
    x_end = x_start + int(round((width + 2 * pad_x) * u))
    if x_end > x_start:
        d.rectangle([x_start, sy - half, x_end, sy - half + thickness], fill=rgba(fill, alpha))


def draw_hungarian_word(im: Image.Image, x: float, y: float, wd: str, f, fill: tuple[int, int, int, int]) -> None:
    """Draw `wd` onto RGBA `im` at `(x, y)`, synthesizing font-native Hungarian `'ő'`/`'Ő'` from `'ó' - 'o'`."""
    d = ImageDraw.Draw(im, 'RGBA')
    if 'ő' not in wd and 'Ő' not in wd:
        d.text((x, y), wd, font=f, fill=fill)
        return
    al_scale = (fill[3] / 255.0) if len(fill) >= 4 else 1.0
    cx = float(x)
    for ch in wd:
        if ch in ('ő', 'Ő'):
            base_ch = 'o' if ch == 'ő' else 'O'
            acute_ch = 'ó' if ch == 'ő' else 'Ó'
            adv = f.getlength(base_ch)
            w_s = int(adv * 2.4) + 24
            h_s = int(f.size * 2.2) + 24
            ox, oy = 10, 10
            im_b = Image.new('L', (w_s, h_s), 0)
            im_a = Image.new('L', (w_s, h_s), 0)
            ImageDraw.Draw(im_b).text((ox, oy), base_ch, font=f, fill=255)
            ImageDraw.Draw(im_a).text((ox, oy), acute_ch, font=f, fill=255)
            ab = np.asarray(im_b, np.int16)
            aa = np.asarray(im_a, np.int16)
            acc = np.clip(aa - ab, 0, 255).astype(np.uint8)
            shift = max(2, int(round(f.size * 0.105)))
            s_l = max(1, shift // 2)
            s_r = shift - s_l + 1
            comb = np.asarray(im_b, np.uint16).copy()
            comb[:, :-s_l] = np.maximum(comb[:, :-s_l], acc[:, s_l:])
            comb[:, s_r:] = np.maximum(comb[:, s_r:], acc[:, :-s_r])
            alpha_u8 = np.clip(np.round(comb * al_scale), 0, 255).astype(np.uint8)
            glyph = Image.new('RGBA', (w_s, h_s), (0, 0, 0, 0))
            glyph.putalpha(Image.fromarray(alpha_u8))
            arr = np.asarray(glyph).copy()
            arr[..., 0], arr[..., 1], arr[..., 2] = fill[0], fill[1], fill[2]
            im.alpha_composite(Image.fromarray(arr), (int(round(cx - ox)), int(round(y - oy))))
            cx += adv
        else:
            d.text((cx, y), ch, font=f, fill=fill)
            cx += f.getlength(ch)


def hungarian_cap_sprite(txt: str, size: float = CAP_SIZE, color=(244, 239, 230), maxw: int = 1480, lead: float = 1.3, s: float = 1.0):
    """Build an `engine.rich`-compatible caption sprite with native `'ő'`/`'Ő'` support."""
    fb, fi = font('serif', size * s), font('serif_i', size * s)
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
        ww = (fi if i else fb).getlength(wd.replace('ő', 'o').replace('Ő', 'O'))
        if cur and curw + sp + ww > maxw * s:
            lines.append((cur, curw))
            cur, curw = [(wd, i, ww)], ww
        else:
            curw += (sp if cur else 0) + ww
            cur.append((wd, i, ww))
    if cur:
        lines.append((cur, curw))
    if len(lines) == 2:
        allw = lines[0][0] + lines[1][0]
        best, bi = 1e9, len(lines[0][0])
        for k in range(1, len(allw)):
            a_ = sum(w_ for _, _, w_ in allw[:k]) + sp * (k - 1)
            b_ = sum(w_ for _, _, w_ in allw[k:]) + sp * (len(allw) - k - 1)
            if max(a_, b_) <= maxw * s and abs(a_ - b_) < best:
                best, bi = abs(a_ - b_), k
        l0, l1 = allw[:bi], allw[bi:]
        lines = [
            (l0, sum(w_ for _, _, w_ in l0) + sp * (len(l0) - 1)),
            (l1, sum(w_ for _, _, w_ in l1) + sp * (len(l1) - 1)),
        ]
    lh = size * s * lead
    pad = int(size * s * 0.4)
    tw = max(w_ for _, w_ in lines)
    im = Image.new('RGBA', (int(tw + 2 * pad), int(lh * len(lines) + 2 * pad)), (0, 0, 0, 0))
    for li, (ws, lw_) in enumerate(lines):
        x = pad + (tw - lw_) / 2
        for wd, i, ww in ws:
            draw_hungarian_word(im, x, pad + li * lh, wd, fi if i else fb, tuple(color) + (255,))
            x += ww + sp
    out = from_pil(im, s, im.size[0] / 2, pad)
    out.nlines = len(lines)
    out.sh = shadow_of(out, 5.0, 0.95)
    return out


def measure_text(txt: str, f_key: str = 'disp', size: float = 60) -> float:
    return font(f_key, size).getlength(txt.replace('ő', 'o').replace('Ő', 'O'))


def wrap_text(txt: str, f_key: str = 'disp', size: float = 60, max_w: float = 1680) -> list[str]:
    """Greedy line wrap preserving explicit `\\n` breaks."""
    out: list[str] = []
    for para in txt.split('\n'):
        words = para.split(' ')
        cur = ''
        for w in words:
            cand = (cur + ' ' + w).strip() if cur else w
            if measure_text(cand, f_key, size) <= max_w or not cur:
                cur = cand
            else:
                out.append(cur)
                cur = w
        if cur:
            out.append(cur)
    return out


def draw_text(
    im: Image.Image,
    x: float,
    y: float,
    txt: str,
    f_key: str = 'disp',
    size: float = 60,
    fill: tuple[int, int, int] = (14, 14, 16),
    alpha: float = 255,
    anchor: str = 'tl',
) -> float:
    """Single-line crisp text draw with anchor alignment and native Hungarian `'ő'`/`'Ő'` synthesis."""
    if alpha <= 1 or not txt:
        return 0.0
    f = font(f_key, size)
    w = f.getlength(txt.replace('ő', 'o').replace('Ő', 'O'))
    h = size * 1.15
    dx, dy = float(x), float(y)
    if anchor in ('tc', 'cc', 'bc'):
        dx -= w / 2.0
    elif anchor in ('tr', 'cr', 'br'):
        dx -= w
    if anchor in ('cl', 'cc', 'cr'):
        dy -= h / 2.0
    elif anchor in ('bl', 'bc', 'br'):
        dy -= h
    col = rgba(fill, alpha)
    if 'ő' in txt or 'Ő' in txt:
        draw_hungarian_word(im, dx, dy, txt, f, col)
    else:
        ImageDraw.Draw(im, 'RGBA').text((dx, dy), txt, font=f, fill=col)
    return w


def draw_text_block(
    im: Image.Image,
    x: float,
    y: float,
    txt: str,
    f_key: str = 'disp',
    size: float = 72,
    fill: tuple[int, int, int] = (14, 14, 16),
    alpha: float = 255,
    max_w: float = 1680,
    lead: float = 1.12,
    align: str = 'l',
) -> tuple[float, float, list[str]]:
    """Multi-line wrapped text block; returns `(total_height, max_line_width, lines)`."""
    lines = wrap_text(txt, f_key, size, max_w=max_w)
    lh = size * lead
    max_lw = 0.0
    for i, ln in enumerate(lines):
        lw = measure_text(ln, f_key, size)
        max_lw = max(max_lw, lw)
        anc = 'tl' if align == 'l' else ('tc' if align == 'c' else 'tr')
        draw_text(im, x, y + i * lh, ln, f_key, size, fill=fill, alpha=alpha, anchor=anc)
    return len(lines) * lh, max_lw, lines


# ==============================================================================
# 2. 2x Supersampled Vector Symbols (Zero Missing-Glyph Tofu Boxes)
# ==============================================================================

def aa_canvas(im: Image.Image, fn, scale: int = 2) -> None:
    """Composite 2x-supersampled antialiased vector shapes onto `im` (works for 16:9 or 9:16 canvases)."""
    cw, ch = im.size
    big = Image.new('RGBA', (cw * scale, ch * scale), (0, 0, 0, 0))
    fn(ImageDraw.Draw(big, 'RGBA'), scale)
    im.alpha_composite(big.resize((cw, ch), Image.Resampling.LANCZOS))


def vec_neq(d: ImageDraw.ImageDraw, cx: int, cy: int, w: int = 58, gap: int = 12, stroke: int = 9, fill=(224, 60, 38), alpha: float = 255) -> None:
    c = rgba(fill, alpha)
    hw = w // 2
    d.line([(cx - hw, cy - gap), (cx + hw, cy - gap)], fill=c, width=stroke)
    d.line([(cx - hw, cy + gap), (cx + hw, cy + gap)], fill=c, width=stroke)
    d.line([(cx + int(hw * 0.62), cy - gap - int(w * 0.31)), (cx - int(hw * 0.62), cy + gap + int(w * 0.31))], fill=c, width=stroke)


def vec_check(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int = 16, stroke: int = 6, fill=(18, 128, 106), alpha: float = 255) -> None:
    c = rgba(fill, alpha)
    p1 = (cx - int(r * 0.85), cy + int(r * 0.05))
    p2 = (cx - int(r * 0.20), cy + int(r * 0.72))
    p3 = (cx + int(r * 0.95), cy - int(r * 0.70))
    d.line([p1, p2, p3], fill=c, width=stroke, joint='curve')


def vec_cross(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int = 15, stroke: int = 6, fill=(224, 60, 38), alpha: float = 255) -> None:
    c = rgba(fill, alpha)
    d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=c, width=stroke)
    d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=c, width=stroke)


def vec_arrow_h(d: ImageDraw.ImageDraw, x0: int, x1: int, y: int, stroke: int = 6, head: int = 15, fill=(14, 14, 16), alpha: float = 255) -> None:
    c = rgba(fill, alpha)
    sgn = 1 if x1 >= x0 else -1
    d.line([(x0, y), (x1 - sgn * 4, y)], fill=c, width=stroke)
    d.polygon([
        (x1, y),
        (x1 - sgn * head, y - int(head * 0.68)),
        (x1 - sgn * head, y + int(head * 0.68)),
    ], fill=c)


# ==============================================================================
# 3. Time-Indexed Animated Media (`GifClip`)
# ==============================================================================

def is_animated_image(path: str) -> bool:
    """Return True if `path` is a multi-frame animated `.gif` or `.webp`."""
    try:
        with Image.open(path) as im:
            return bool(getattr(im, 'is_animated', False) and int(getattr(im, 'n_frames', 1)) > 1)
    except OSError:
        return False


class GifClip:
    """Cached, frame-accurate animated `.gif`/`.webp` player indexed by elapsed seconds.

    De-quantizes GIF89a `10 ms` centisecond jitter (`30, 30, 40 ms` = `33.33 ms`) back to true 1:1 `FPS`
    cadence when the clip's mean frame interval matches `1 / FPS`, eliminating 30-fps phase-beat stutter.
    """

    def __init__(self, path: str, dedup_pulldown: bool = True):
        self.path = path
        with Image.open(path) as im:
            raw_frames: list[Image.Image] = []
            raw_durs: list[float] = []
            for fr in ImageSequence.Iterator(im):
                raw_ms = float(fr.info.get('duration', 33.333))
                raw_frames.append(fr.convert('RGBA'))
                raw_durs.append(max(0.02, raw_ms / 1000.0))
        if not raw_frames:
            raise ValueError(f'No frames decoded from {path}')

        # Internet GIF hosts (Tenor/Giphy) frequently re-encode 24fps clips to 30fps by baking duplicate frames
        # every 5th frame (`6, 11, 16...`), causing 24-on-30 stutter. Detect and strip baked pulldown duplicates:
        if dedup_pulldown and len(raw_frames) >= 10:
            arrs = [np.asarray(f, dtype=np.int16)[..., :3] for f in raw_frames]
            diffs = [float(np.abs(arrs[i] - arrs[i - 1]).mean()) for i in range(1, len(raw_frames))]
            # GIF89a 256-color Floyd-Steinberg dithering adds ~0.3..1.4 RGB noise to duplicated pulldown frames,
            # while real motion frames sit at >= 5.0 (`median_diff` ~ 8..15).
            dup_thresh = max(0.25, min(1.65, 0.28 * float(np.median(diffs))))
            dup_mask = [False] + [
                diffs[i - 1] < dup_thresh and raw_durs[i] <= 0.055
                for i in range(1, len(raw_frames))
            ]
            dup_ratio = sum(dup_mask) / float(len(raw_frames))
            if 0.08 <= dup_ratio <= 0.35:
                kept = [(f, d) for (f, d), is_dup in zip(zip(raw_frames, raw_durs), dup_mask) if not is_dup]
                if len(kept) >= 4:
                    raw_frames = [f for f, _ in kept]
                    raw_durs = [d for _, d in kept]

        times: list[float] = []
        acc = 0.0
        for d_s in raw_durs:
            times.append(acc)
            acc += d_s

        self.frames = raw_frames
        mean_dur = acc / len(raw_frames)
        target_dt = 1.0 / float(_eng.FPS)
        # GIF89a stores delays in 10ms centiseconds (`0.03, 0.03, 0.04` for 30fps). Restore uniform `1/FPS` steps:
        if len(raw_frames) >= 3 and abs(mean_dur - target_dt) <= 0.004 and max(raw_durs) <= 0.055:
            self.uniform_fps: float | None = float(_eng.FPS)
            self.times = [i * target_dt for i in range(len(raw_frames))]
            self.duration = len(raw_frames) * target_dt
        else:
            self.uniform_fps = None
            self.times = times
            self.duration = max(0.05, acc)

    @property
    def n_frames(self) -> int:
        return len(self.frames)

    def frame_index(self, t_elapsed: float, loop: bool = True, start_s: float = 0.0, end_s: float | None = None) -> int:
        n = len(self.frames)
        if n == 1:
            return 0
        s0 = max(0.0, min(float(start_s), self.duration - 0.04))
        s1 = self.duration if end_s is None else max(s0 + 0.04, min(float(end_s), self.duration))
        span = max(0.04, s1 - s0)
        t_q = float(max(0.0, t_elapsed))
        t_abs = s0 + ((t_q % span) if loop else min(t_q, span - 1e-4))
        if self.uniform_fps is not None:
            idx = int(round(t_abs * self.uniform_fps))
            return max(0, min(idx, n - 1))
        t_mod = min(t_abs + 1e-6, self.duration - 1e-4)
        lo, hi = 0, n - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.times[mid] <= t_mod:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def frame_at(self, t_elapsed: float, loop: bool = True, start_s: float = 0.0, end_s: float | None = None) -> Image.Image:
        return self.frames[self.frame_index(t_elapsed, loop=loop, start_s=start_s, end_s=end_s)]


_gif_clip_cache: dict[str, GifClip] = {}


def get_gif_clip(path: str) -> GifClip:
    ap = os.path.abspath(path)
    if ap not in _gif_clip_cache:
        _gif_clip_cache[ap] = GifClip(ap)
    return _gif_clip_cache[ap]


def paste_gif(
    im: Image.Image,
    d: ImageDraw.ImageDraw,
    path: str,
    t_elapsed: float,
    rect: tuple[int, int, int, int],
    fit: str = 'cover',
    border_col: tuple[int, int, int] = (14, 14, 16),
    border_w: int = 4,
    dim: float = 1.0,
    matte_col: tuple[int, int, int] = (238, 234, 223),
    start_s: float = 0.0,
    end_s: float | None = None,
) -> None:
    """Composite the active frame of `path` at `t_elapsed` seconds (trimmed to `[start_s, end_s]`) inside `rect`."""
    x0, y0, x1, y1 = rect
    tw, th = max(2, x1 - x0), max(2, y1 - y0)
    src = get_gif_clip(path).frame_at(t_elapsed, start_s=start_s, end_s=end_s)
    sw, sh = src.size
    if fit == 'contain':
        scale = min(tw / float(sw), th / float(sh))
        nw, nh = max(1, int(round(sw * scale))), max(1, int(round(sh * scale)))
        resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new('RGBA', (tw, th), rgba(matte_col, 255))
        canvas.alpha_composite(resized, ((tw - nw) // 2, (th - nh) // 2))
        cropped = canvas
    else:
        scale = max(tw / float(sw), th / float(sh))
        nw, nh = max(tw, int(round(sw * scale))), max(th, int(round(sh * scale)))
        resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
        cx, cy = (nw - tw) // 2, (nh - th) // 2
        cropped = resized.crop((cx, cy, cx + tw, cy + th))
    if dim < 0.999:
        arr = np.asarray(cropped, dtype=np.float32).copy()
        arr[..., :3] = arr[..., :3] * dim + np.array(matte_col, dtype=np.float32) * (1.0 - dim)
        cropped = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    im.alpha_composite(cropped, (x0, y0))
    if border_w > 0:
        d.rectangle([x0, y0, x1, y1], outline=rgba(border_col, 255), width=border_w)


# ==============================================================================
# 4. Three-Channel Orthogonal Editorial Topologies (`EditorialTheme`, `DiptychScene`)
# ==============================================================================

@dataclass(frozen=True)
class EditorialTheme:
    """Configurable visual palette & typographic voices for an editorial or diptych film."""
    bg_prose: tuple[int, int, int] = (244, 241, 232)
    bg_stage: tuple[int, int, int] = (238, 234, 223)
    ink: tuple[int, int, int] = (14, 14, 16)
    ink_past: tuple[int, int, int] = (158, 152, 142)
    ink_cite: tuple[int, int, int] = (132, 126, 116)
    accent: tuple[int, int, int] = (224, 60, 38)
    rule: tuple[int, int, int] = (206, 200, 188)
    slide_bg: tuple[int, int, int] = (14, 14, 16)
    slide_fg: tuple[int, int, int] = (244, 241, 232)
    font_slide: str = 'serif_b'
    font_active: str = 'serif_b'
    font_past: str = 'serif'
    font_cite: str = 'mono'
    split_x: int = 856
    stage_pad_x: int = 60


def draw_opening_title(
    im: Image.Image,
    d: ImageDraw.ImageDraw,
    t: float,
    t0: float,
    t1: float,
    title: str,
    byline: str = '',
    theme: EditorialTheme = EditorialTheme(),
    byline_col: tuple[int, int, int] = (186, 180, 170),
) -> None:
    """Full-bleed opening film title card (`title` + staggered `byline`) fading cleanly to `slide_bg` before `t1`."""
    d.rectangle([0, 0, W, H], fill=rgba(theme.slide_bg, 255))
    u_out = 1.0 - seg(t, t1 - 0.34, t1 - 0.04)
    if u_out <= 0.01:
        return

    u_t = eo(seg(t, t0 + 0.06, t0 + 0.44), 3)
    al_t = int(255 * seg(t, t0 + 0.06, t0 + 0.30) * u_out)
    dy_t = int(16 * (1.0 - u_t))
    sz = 92
    while sz > 60 and measure_text(title, theme.font_slide, sz) > 1560:
        sz -= 4
    center_y = (H * 0.455) if byline else (H * 0.5)
    y_title = cap_center_y(center_y + dy_t, theme.font_slide, sz)
    draw_text(im, W // 2, y_title, title, theme.font_slide, sz, fill=theme.slide_fg, alpha=al_t, anchor='tc')

    if byline:
        u_b = eo(seg(t, t0 + 0.24, t0 + 0.60), 3)
        al_b = int(255 * seg(t, t0 + 0.24, t0 + 0.48) * u_out)
        dy_b = int(12 * (1.0 - u_b))
        y_by = cap_center_y(H * 0.565 + dy_b, theme.font_past, 38)
        draw_text(im, W // 2, y_by, byline, theme.font_past, 38, fill=byline_col, alpha=al_b, anchor='tc')


def draw_caesura_slide(
    im: Image.Image,
    d: ImageDraw.ImageDraw,
    t: float,
    t0: float,
    statement: str,
    theme: EditorialTheme = EditorialTheme(),
) -> None:
    """Naked full-bleed chapter/group-statement slide showing ONLY `statement`, optically centered."""
    d.rectangle([0, 0, W, H], fill=rgba(theme.slide_bg, 255))
    u_in = eo(seg(t, t0, t0 + 0.34), 3)
    al = int(255 * seg(t, t0, t0 + 0.22))
    dy = int(18 * (1.0 - u_in))
    sz = 96
    while sz > 64 and measure_text(statement, theme.font_slide, sz) > 1560:
        sz -= 4
    y_top = cap_center_y(H * 0.5 + dy, theme.font_slide, sz)
    draw_text(im, W // 2, y_top, statement, theme.font_slide, sz, fill=theme.slide_fg, alpha=al, anchor='tc')


def draw_citation_rule(
    im: Image.Image,
    d: ImageDraw.ImageDraw,
    cite_txt: str,
    x0: int,
    x1: int,
    y_rule: int = 984,
    theme: EditorialTheme = EditorialTheme(),
    alpha: float = 255,
) -> None:
    """Unmarked Tufte bibliographic line below a hairline rule (zero `'SOURCE:'` administrative debris)."""
    if not cite_txt or alpha <= 2:
        return
    d.line([(x0, y_rule), (x1, y_rule)], fill=rgba(theme.rule, alpha), width=1)
    max_w = max(100, x1 - x0)
    sz = 16
    while sz > 12 and measure_text(cite_txt, theme.font_cite, sz) > max_w:
        sz -= 1
    draw_text(im, x0, y_rule + 14, cite_txt, theme.font_cite, sz, fill=theme.ink_cite, alpha=alpha)


class DiptychScene(Scene):
    """Three-channel orthogonal diptych scene (`Voice | Witness + Provenance`):
      - Optional film opening title card (`opening_title = ('Title', 'by Author')`) during `[0, ts[0])`.
      - Optional naked full-bleed caesura slide on `caps[0]` (`caesura_opening = True`).
      - Left pane (`0..theme.split_x`): cumulative essay prose building down the page, active line
        marked by an optical margin bar, prior lines resting in `theme.ink_past`.
      - Right pane (`theme.split_x..W`): contrapuntal visual stage (`paint_visual(im, d, t, beat_idx)`).
    """
    theme: EditorialTheme = EditorialTheme()
    opening_title: tuple[str, str] | None = None
    caesura_opening: bool = True
    diegetic_text: bool = True
    fin: float = 0.22
    fout: float = 0.0

    def pre(self) -> None:
        self.actions: list[dict] = []
        self.ts: list[float] = []

    @property
    def stage_bounds(self) -> tuple[int, int]:
        return (self.theme.split_x + self.theme.stage_pad_x, W - self.theme.stage_pad_x)

    def cap(self, key: str, txt: str, dur: float | None = None, lead: float = 0.0) -> float:
        if ('ő' in txt or 'Ő' in txt) and txt not in _eng._cap_cache:
            _eng._cap_cache[txt] = hungarian_cap_sprite(txt)
        if dur is None:
            words = len(txt.replace('*', '').split())
            dur = max(2.70, 1.05 + words * 0.335)
        return super().cap(key, txt, dur=dur, lead=lead)

    def breath(self, key: str, dur: float = 1.45) -> float:
        return self.hold(key, dur)

    def act(self, kind: str, t0: float, span: float = 0.22, xy: tuple[float, float] = (1380, 520), snd_name: str | None = None, **kw) -> None:
        self.actions.append(dict(kind=kind, t0=float(t0), t1=float(t0 + span), xy=xy, fg=bool(snd_name)))
        if snd_name:
            self.snd(t0, snd_name, **kw)

    def active_beat(self, t: float) -> int:
        idx = 0
        for i, tc in enumerate(self.ts):
            if t >= tc - 0.12:
                idx = i
        return idx

    def draw_prose_column(self, im: Image.Image, d: ImageDraw.ImageDraw, t: float) -> None:
        th = self.theme
        n_beats = len(self.caps)
        base_sz = 29 if n_beats >= 10 else (30 if n_beats >= 8 else 33)
        head_sz = base_sz + 5
        left_x = 84
        max_w = max(240, th.split_x - left_x - 60)
        gap = 15 if n_beats >= 10 else (18 if n_beats >= 8 else 22)

        entries = []
        total_h = 0.0
        for i, (ca, _cb, tx) in enumerate(self.caps):
            sz = head_sz if i == 0 else base_sz
            lines = wrap_text(tx, th.font_active, sz, max_w=max_w)
            bh = len(lines) * sz * 1.28
            entries.append((i, ca, sz, lines, bh))
            total_h += bh + (gap + 8 if i == 0 else gap)

        y_cur = max(72.0, (H - total_h) * 0.5 - 10.0)
        cur_idx = self.active_beat(t)

        for i, ca, sz, lines, bh in entries:
            t_appear = (self.ts[1] - 0.12 if len(self.ts) >= 2 else ca) if i == 0 else (ca - 0.10)
            if t < t_appear:
                break
            al = 255 if i == 0 else int(255 * seg(t, t_appear, t_appear + 0.22))
            is_active = (i == cur_idx)
            lh = sz * 1.28
            if i == 0:
                col = th.ink
                fk = th.font_active
            elif is_active:
                col = th.ink
                fk = th.font_active
                fm = font_metrics(fk, sz)
                bar_y0 = y_cur + fm.cap_top
                bar_y1 = y_cur + (len(lines) - 1) * lh + fm.baseline
                u_bar = eo(seg(t, t_appear, t_appear + 0.22), 3)
                d.rectangle([left_x - 24, int(round(bar_y0)), left_x - 19, int(round(bar_y0 + (bar_y1 - bar_y0) * u_bar))],
                            fill=rgba(th.accent, al))
            else:
                col = th.ink_past
                fk = th.font_past

            for li, ln in enumerate(lines):
                draw_text(im, left_x, y_cur + li * lh, ln, fk, sz, fill=col, alpha=al)
            y_cur += bh + (gap + 8 if i == 0 else gap)

    def paint_visual(self, im: Image.Image, d: ImageDraw.ImageDraw, t: float, beat_idx: int) -> None:
        pass

    def frame(self, t: float) -> np.ndarray:
        th = self.theme
        im = Image.new('RGBA', (W, H), rgba(th.bg_prose, 255))
        d = ImageDraw.Draw(im, 'RGBA')

        if self.opening_title and self.ts and t < self.ts[0]:
            t_str, by_str = self.opening_title
            draw_opening_title(im, d, t, 0.0, self.ts[0], t_str, by_str, theme=th)
        elif self.caesura_opening and self.ts and len(self.ts) >= 2 and t < self.ts[1] - 0.12:
            draw_caesura_slide(im, d, t, self.ts[0], self.caps[0][2], theme=th)
        else:
            d.rectangle([th.split_x, 0, W, H], fill=rgba(th.bg_stage, 255))
            d.line([(th.split_x, 0), (th.split_x, H)], fill=rgba(th.rule, 255), width=2)
            self.draw_prose_column(im, d, t)
            self.paint_visual(im, d, t, self.active_beat(t))

        fr = np.asarray(im.convert('RGB'), dtype=np.uint8).copy()
        if self.fin and t < self.fin:
            g = ss(seg(t, 0.0, self.fin))
            bg_arr = np.array(th.slide_bg, dtype=np.float32)
            fr = np.clip(bg_arr + (fr.astype(np.float32) - bg_arr) * g, 0, 255).astype(np.uint8)
        if self.fout and t > self.dur - self.fout:
            g = 1.0 - ss(seg(t, self.dur - self.fout, self.dur))
            fr = np.clip(fr.astype(np.float32) * g, 0, 255).astype(np.uint8)
        return fr
