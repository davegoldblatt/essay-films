"""World-agnostic data-driven Tufte plotting primitives (`DataPlot`, `PlotSeries`, `PlotTheme`, `series_from_csv`).

Designed so any scene grammar (`DiptychScene`, `Poster`, `9:16` vertical shorts in `SAFE_STAGE_9X16`, dark
terminal/blueprint worlds, or `props.plot_card` sprites on a `Desk`) shares one exact numeric coordinate
and rendering layer without coupling to any single film's visual surface:

  - Exact numeric mapping (`plot.data_xy(x, y)` and `plot.uv(u, v)`) across `'linear'` or `'log'` scales,
    plus `series_from_csv(...)` so curves, bars, and callouts are driven by real data rather than eyeballed pixels.
  - Smooth fractional `progress` (`0.0 .. 1.0`) polyline interpolation for live animated curves, area wedges,
    bar series, and scatter points rendered at 2x supersampling (`aa_canvas`).
  - Tufte range-frame / baseline axes and direct curve/bar labeling (zero legend boxes, zero heavy grid cages),
    using `editorial.font_metrics` + segment-distance clearance so direct labels automatically avoid colliding
    with plotted curves.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass, field
import math
from typing import Callable, Iterable, Sequence
from PIL import Image, ImageDraw

from .editorial import aa_canvas, draw_text, font_metrics, measure_text, rgba


@dataclass(frozen=True)
class PlotTheme:
    """Configurable colors and font keys for `DataPlot` (defaults to high-contrast ink on transparent bg)."""
    ink: tuple[int, int, int] = (20, 20, 24)
    muted: tuple[int, int, int] = (124, 120, 112)
    axis: tuple[int, int, int] = (46, 46, 52)
    rule: tuple[int, int, int] = (206, 200, 188)
    bg: tuple[int, int, int] | None = None
    series_default: tuple[int, int, int] = (18, 128, 106)
    font_title: str = 'mono_b'
    font_tick: str = 'mono'
    font_label: str = 'mono_b'
    font_value: str = 'disp'
    title_size: int = 21
    tick_size: int = 17
    label_size: int = 20


@dataclass
class PlotSeries:
    """A single numeric data series (`kind = 'line' | 'area' | 'bars' | 'scatter'`)."""
    points: list[tuple[float, float]]
    kind: str = 'line'
    label: str = ''
    color: tuple[int, int, int] | None = None
    stroke_w: int = 7
    area_alpha: int = 220
    bar_width_frac: float = 0.62
    point_r: int = 7
    bar_labels: Sequence[str] = field(default_factory=tuple)


def coerce_series(item: PlotSeries | dict) -> PlotSeries:
    if isinstance(item, PlotSeries):
        return item
    if isinstance(item, dict):
        return PlotSeries(
            points=[(float(x), float(y)) for x, y in item['points']],
            kind=str(item.get('kind', 'line')),
            label=str(item.get('label', '')),
            color=tuple(item['color']) if item.get('color') is not None else None,
            stroke_w=int(item.get('stroke_w', 7)),
            area_alpha=int(item.get('area_alpha', 220)),
            bar_width_frac=float(item.get('bar_width_frac', 0.62)),
            point_r=int(item.get('point_r', 7)),
            bar_labels=tuple(item.get('bar_labels', ())),
        )
    raise TypeError(f'Expected PlotSeries or dict, got {type(item)!r}')


def series_from_csv(
    path: str,
    x_col: str | int = 0,
    y_col: str | int = 1,
    **series_kw,
) -> PlotSeries:
    """Load exact `(x, y)` numeric pairs from a CSV file (by column name or integer index)."""
    pts: list[tuple[float, float]] = []
    with open(path, newline='', encoding='utf-8') as fh:
        if isinstance(x_col, int) and isinstance(y_col, int):
            reader = csv.reader(fh)
            for idx, row in enumerate(reader):
                if not row:
                    continue
                try:
                    pts.append((float(row[x_col]), float(row[y_col])))
                except ValueError:
                    if idx == 0:
                        continue
                    raise
        else:
            dreader = csv.DictReader(fh)
            for row in dreader:
                if row.get(str(x_col)) in (None, '') or row.get(str(y_col)) in (None, ''):
                    continue
                pts.append((float(row[str(x_col)]), float(row[str(y_col)])))
    if not pts:
        raise ValueError(f'No numeric points loaded from {path}')
    return PlotSeries(points=pts, **series_kw)


def _scale_val(v: float, scale: str) -> float:
    if scale == 'log':
        if v <= 0:
            raise ValueError(f'Log scale requires positive domain/values, got {v}')
        return math.log10(v)
    return float(v)


def _seg_rect_dist(
    p0: tuple[float, float],
    p1: tuple[float, float],
    rect: tuple[float, float, float, float],
) -> float:
    """Minimum Euclidean distance between line segment `p0..p1` and axis-aligned box `rect`."""
    rx0, ry0, rx1, ry1 = rect
    # Sample 9 points along segment for fast, exact-enough clearance check against label ink box
    best = 1e9
    for k in range(9):
        u = k / 8.0
        px = p0[0] + (p1[0] - p0[0]) * u
        py = p0[1] + (p1[1] - p0[1]) * u
        dx = max(rx0 - px, 0.0, px - rx1)
        dy = max(ry0 - py, 0.0, py - ry1)
        d = math.hypot(dx, dy)
        if d < best:
            best = d
            if best <= 0.0:
                return 0.0
    return best


class DataPlot:
    """Exact data-coordinate transformer and Tufte chart renderer inside `rect = (x0, y0, x1, y1)`."""

    def __init__(
        self,
        rect: tuple[float, float, float, float],
        x_domain: tuple[float, float],
        y_domain: tuple[float, float],
        x_scale: str = 'linear',
        y_scale: str = 'linear',
        pad: tuple[float, float, float, float] = (68.0, 52.0, 48.0, 52.0),  # left, top, right, bottom
        theme: PlotTheme = PlotTheme(),
    ):
        self.outer_rect = (float(rect[0]), float(rect[1]), float(rect[2]), float(rect[3]))
        pl, pt, pr, pb = pad
        self.plot_rect = (
            self.outer_rect[0] + pl,
            self.outer_rect[1] + pt,
            max(self.outer_rect[0] + pl + 16.0, self.outer_rect[2] - pr),
            max(self.outer_rect[1] + pt + 16.0, self.outer_rect[3] - pb),
        )
        self.x_domain = (float(x_domain[0]), float(x_domain[1]))
        self.y_domain = (float(y_domain[0]), float(y_domain[1]))
        if self.x_domain[1] == self.x_domain[0] or self.y_domain[1] == self.y_domain[0]:
            raise ValueError('x_domain and y_domain must have non-zero span')
        self.x_scale = x_scale
        self.y_scale = y_scale
        self.theme = theme
        self._sx0 = _scale_val(self.x_domain[0], x_scale)
        self._sx1 = _scale_val(self.x_domain[1], x_scale)
        self._sy0 = _scale_val(self.y_domain[0], y_scale)
        self._sy1 = _scale_val(self.y_domain[1], y_scale)

    @property
    def inner_size(self) -> tuple[float, float]:
        x0, y0, x1, y1 = self.plot_rect
        return (x1 - x0, y1 - y0)

    def norm_u(self, x_val: float) -> float:
        return (_scale_val(float(x_val), self.x_scale) - self._sx0) / (self._sx1 - self._sx0)

    def norm_v(self, y_val: float) -> float:
        # `v = 0.0` is top (`y_domain[1]`), `v = 1.0` is bottom (`y_domain[0]`)
        frac = (_scale_val(float(y_val), self.y_scale) - self._sy0) / (self._sy1 - self._sy0)
        return 1.0 - frac

    def uv(self, u: float, v: float) -> tuple[float, float]:
        """Map normalized `[0..1, 0..1]` plot-area coordinates (`u` left->right, `v` top->bottom) to pixels."""
        x0, y0, x1, y1 = self.plot_rect
        return (x0 + float(u) * (x1 - x0), y0 + float(v) * (y1 - y0))

    def data_xy(self, x_val: float, y_val: float) -> tuple[float, float]:
        """Map exact numeric `(x_val, y_val)` data coordinates to `(px, py)` canvas pixels."""
        return self.uv(self.norm_u(x_val), self.norm_v(y_val))

    def polyline(self, points: Sequence[tuple[float, float]], progress: float = 1.0) -> list[tuple[float, float]]:
        """Convert data `(x, y)` pairs to pixel `(px, py)` polyline truncated smoothly at fractional `progress`."""
        p = max(0.0, min(1.0, float(progress)))
        if not points or p <= 0.0:
            return []
        px_pts = [self.data_xy(x, y) for x, y in points]
        if len(px_pts) == 1 or p >= 0.9999:
            return px_pts
        seg_lens = [
            math.hypot(px_pts[i + 1][0] - px_pts[i][0], px_pts[i + 1][1] - px_pts[i][1])
            for i in range(len(px_pts) - 1)
        ]
        total_len = sum(seg_lens)
        if total_len <= 1e-6:
            return px_pts[:1]
        target = total_len * p
        out = [px_pts[0]]
        acc = 0.0
        for i, sl in enumerate(seg_lens):
            if acc + sl >= target:
                rem = (target - acc) / max(sl, 1e-9)
                x0, y0 = px_pts[i]
                x1, y1 = px_pts[i + 1]
                out.append((x0 + (x1 - x0) * rem, y0 + (y1 - y0) * rem))
                break
            out.append(px_pts[i + 1])
            acc += sl
        return out

    def place_direct_label(
        self,
        label: str,
        anchor_px: tuple[float, float],
        avoid_segments: Sequence[tuple[tuple[float, float], tuple[float, float]]],
        avoid_boxes: Sequence[tuple[float, float, float, float]] = (),
        area_envelopes: Sequence[Sequence[tuple[float, float]]] = (),
        start_px: tuple[float, float] | None = None,
        f_key: str | None = None,
        size: float | None = None,
    ) -> tuple[float, float, str, tuple[float, float, float, float]]:
        """Choose `(x, y_top, align_anchor, ink_bbox)` for a Tufte direct label near `anchor_px` that stays
        inside `outer_rect` and maximizes clearance from `avoid_segments`, filled `area_envelopes`, and `avoid_boxes`.
        """
        th = self.theme
        fk = f_key or th.font_label
        sz = float(size or th.label_size)
        w = measure_text(label, fk, sz)
        fm = font_metrics(fk, sz)
        ink_h = max(8.0, fm.baseline - fm.cap_top)

        ax, ay = anchor_px
        ox0, oy0, ox1, oy1 = self.outer_rect
        px0, py0, px1, py1 = self.plot_rect

        # Candidate placements `(draw_x, y_top, anchor, preference_bonus)` ordered by Tufte direct-label ergonomics
        cands = [
            (ax + 14.0, ay - fm.cap_mid, 'tl', 6.0),
            (ax, ay - 14.0 - fm.baseline, 'tc', 5.0),
            (ax, ay + 14.0 - fm.cap_top, 'tc', 4.0),
            (ax - 14.0, ay - fm.cap_mid, 'tr', 3.5),
            (ax - 8.0, ay - 16.0 - fm.baseline, 'tr', 3.2),
        ]
        if start_px is not None:
            sx, sy = start_px
            cands.extend([
                (sx + 10.0, sy - 12.0 - fm.baseline, 'tl', 3.0),
                (sx + 10.0, sy + 12.0 - fm.cap_top, 'tl', 2.6),
            ])
        cands.append((px0 + 12.0, py0 + 8.0 - fm.cap_top, 'tl', 1.0))

        best_choice = None
        best_score = -1e9
        for dx, yt, anc, pref in cands:
            if anc == 'tl':
                bx0 = dx
            elif anc == 'tc':
                bx0 = dx - w * 0.5
            else:
                bx0 = dx - w
            bx1 = bx0 + w
            by0 = yt + fm.cap_top
            by1 = by0 + ink_h
            pad_box = (bx0 - 5.0, by0 - 4.0, bx1 + 5.0, by1 + 4.0)

            # Penalize stepping outside `outer_rect`
            out_pen = (
                max(0.0, (ox0 + 6.0) - bx0)
                + max(0.0, bx1 - (ox1 - 6.0))
                + max(0.0, (oy0 + 6.0) - by0)
                + max(0.0, by1 - (oy1 - 6.0))
            ) * 4.0

            min_seg_d = min(
                (_seg_rect_dist(s0, s1, pad_box) for s0, s1 in avoid_segments),
                default=48.0,
            )
            min_box_d = 48.0
            for ob in avoid_boxes:
                ov_x = min(pad_box[2], ob[2]) - max(pad_box[0], ob[0])
                ov_y = min(pad_box[3], ob[3]) - max(pad_box[1], ob[1])
                if ov_x > 0 and ov_y > 0:
                    min_box_d = -max(ov_x, ov_y)
                    break

            # Penalize placing a direct label over a filled area wedge (low contrast)
            area_pen = 0.0
            cx_mid, cy_mid = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
            for env_pts in area_envelopes:
                for k in range(len(env_pts) - 1):
                    ex0, ey0 = env_pts[k]
                    ex1, ey1 = env_pts[k + 1]
                    lo_x, hi_x = min(ex0, ex1), max(ex0, ex1)
                    if lo_x - 4.0 <= cx_mid <= hi_x + 4.0:
                        u_e = 0.5 if abs(ex1 - ex0) < 1e-6 else max(0.0, min(1.0, (cx_mid - ex0) / (ex1 - ex0)))
                        ey_at = ey0 + (ey1 - ey0) * u_e
                        if ey_at - 4.0 <= cy_mid <= py1 + 2.0:
                            area_pen = 22.0
                            break

            clearance = min(min_seg_d, 28.0) + (0.0 if min_box_d >= 0 else min_box_d * 5.0)
            score = clearance + pref - out_pen - area_pen
            if score > best_score:
                best_score = score
                best_choice = (dx, yt, anc, pad_box)

        assert best_choice is not None
        return best_choice

    def draw_axes(
        self,
        im: Image.Image,
        d: ImageDraw.ImageDraw | None = None,
        title: str = '',
        x_ticks: Sequence[float] = (),
        y_ticks: Sequence[float] = (),
        x_fmt: Callable[[float], str] = lambda v: f'{v:g}',
        y_fmt: Callable[[float], str] = lambda v: f'{v:g}',
        show_y_guides: bool = False,
    ) -> None:
        """Draw clean Tufte baseline/range axes and minimal tick marks (no boxed cage)."""
        th = self.theme
        d = d or ImageDraw.Draw(im, 'RGBA')
        ox0, oy0, ox1, oy1 = self.outer_rect
        px0, py0, px1, py1 = self.plot_rect

        if th.bg is not None:
            d.rectangle([int(round(ox0)), int(round(oy0)), int(round(ox1)), int(round(oy1))], fill=rgba(th.bg, 255))

        if title:
            draw_text(im, px0, oy0 + 10, title, th.font_title, th.title_size, fill=th.ink)

        # Quiet horizontal guide hairlines only when explicitly requested; otherwise clean tick marks only
        for yv in y_ticks:
            _, py = self.data_xy(self.x_domain[0], yv)
            ipy = int(round(py))
            if show_y_guides:
                d.line([(int(round(px0)), ipy), (int(round(px1)), ipy)], fill=rgba(th.rule, 170), width=1)
            else:
                d.line([(int(round(px0 - 6)), ipy), (int(round(px0)), ipy)], fill=rgba(th.axis, 220), width=2)
            fm_t = font_metrics(th.font_tick, th.tick_size)
            draw_text(im, px0 - 10, py - fm_t.cap_mid, y_fmt(yv), th.font_tick, th.tick_size, fill=th.muted, anchor='tr')

        # Bottom baseline rule
        d.line([(int(round(px0)), int(round(py1))), (int(round(px1)), int(round(py1)))], fill=rgba(th.axis, 255), width=3)

        for xv in x_ticks:
            px, _ = self.data_xy(xv, self.y_domain[0])
            ipx = int(round(px))
            d.line([(ipx, int(round(py1))), (ipx, int(round(py1 + 6)))], fill=rgba(th.axis, 220), width=2)
            draw_text(im, px, py1 + 11, x_fmt(xv), th.font_tick, th.tick_size, fill=th.muted, anchor='tc')

    def render(
        self,
        im: Image.Image,
        series_list: Iterable[PlotSeries | dict],
        progress: float = 1.0,
        title: str = '',
        x_ticks: Sequence[float] = (),
        y_ticks: Sequence[float] = (),
        x_fmt: Callable[[float], str] = lambda v: f'{v:g}',
        y_fmt: Callable[[float], str] = lambda v: f'{v:g}',
        show_y_guides: bool = False,
        draw_axes: bool = True,
    ) -> list[tuple[float, float, float, float]]:
        """Render axes + all `series_list` at `progress in [0..1]` onto `im`, returning placed direct-label boxes."""
        th = self.theme
        d = ImageDraw.Draw(im, 'RGBA')
        if draw_axes:
            self.draw_axes(im, d, title=title, x_ticks=x_ticks, y_ticks=y_ticks, x_fmt=x_fmt, y_fmt=y_fmt, show_y_guides=show_y_guides)

        coerced = [coerce_series(s) for s in series_list]
        p = max(0.0, min(1.0, float(progress)))
        _, _, _, py_base = self.plot_rect

        # Collect all active curve segments so direct labels avoid EVERY plotted series
        all_segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
        area_envs: list[list[tuple[float, float]]] = []
        polylines: list[list[tuple[float, float]]] = []
        for s in coerced:
            if s.kind in ('line', 'area'):
                pl = self.polyline(s.points, progress=p)
                polylines.append(pl)
                if s.kind == 'area' and len(pl) >= 2:
                    area_envs.append(pl)
                for i in range(len(pl) - 1):
                    all_segs.append((pl[i], pl[i + 1]))
            else:
                polylines.append([self.data_xy(x, y) for x, y in s.points])

        def _aa_draw(da: ImageDraw.ImageDraw, sc: int) -> None:
            for s, pl in zip(coerced, polylines):
                col = s.color or th.series_default
                if s.kind == 'area' and len(pl) >= 2:
                    poly = [(pl[0][0] * sc, py_base * sc)] + [(x * sc, y * sc) for x, y in pl] + [(pl[-1][0] * sc, py_base * sc)]
                    da.polygon(poly, fill=rgba(col, s.area_alpha))
                    da.line([(x * sc, y * sc) for x, y in pl], fill=rgba(col, 255), width=s.stroke_w * sc, joint='curve')
                elif s.kind == 'line' and len(pl) >= 2:
                    da.line([(x * sc, y * sc) for x, y in pl], fill=rgba(col, 255), width=s.stroke_w * sc, joint='curve')
                elif s.kind == 'scatter':
                    n_show = max(0, int(round(len(pl) * p)))
                    for x, y in pl[:n_show]:
                        r = s.point_r * sc
                        da.ellipse([x * sc - r, y * sc - r, x * sc + r, y * sc + r], fill=rgba(col, 255))
                elif s.kind == 'bars' and pl:
                    iw, _ = self.inner_size
                    slot_w = iw / max(1, len(pl))
                    bw = max(6.0, slot_w * s.bar_width_frac)
                    for px, py in pl:
                        bh = (py_base - py) * p
                        top_y = py_base - bh
                        x0_b, x1_b = px - bw * 0.5, px + bw * 0.5
                        if x1_b > x0_b and py_base >= top_y:
                            da.rectangle([x0_b * sc, top_y * sc, x1_b * sc, py_base * sc], fill=rgba(col, 255))
                            all_segs.append(((x0_b, top_y), (x1_b, top_y)))

        aa_canvas(im, _aa_draw, scale=2)

        label_boxes: list[tuple[float, float, float, float]] = []
        if p > 0.15:
            for s, pl in zip(coerced, polylines):
                col = s.color or th.series_default
                if s.kind == 'bars' and s.bar_labels:
                    for (px, py), bl in zip(pl, s.bar_labels):
                        if bl:
                            top_y = py_base - (py_base - py) * p
                            draw_text(im, px, top_y - 26, bl, th.font_label, th.label_size, fill=col, anchor='tc')
                if s.label and pl:
                    tip = pl[-1] if s.kind != 'bars' else (pl[-1][0], py_base - (py_base - pl[-1][1]) * p)
                    start_p = pl[0] if len(pl) >= 2 and s.kind in ('line', 'area') else None
                    dx, yt, anc, box = self.place_direct_label(
                        s.label, tip, all_segs, avoid_boxes=label_boxes, area_envelopes=area_envs, start_px=start_p,
                    )
                    draw_text(im, dx, yt, s.label, th.font_label, th.label_size, fill=col, anchor=anc)
                    label_boxes.append(box)

        return label_boxes
