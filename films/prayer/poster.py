"""Film-specific palette and asset bindings for `films/prayer` ("The AI Skeptic's Prayer", v3),
built on the shared `essayfilm.editorial` toolkit (`DiptychScene`, `FontMetrics`, `GifClip`).
"""
from __future__ import annotations

import os
from essayfilm.engine import *
from essayfilm.editorial import (
    DiptychScene as _BaseDiptychScene,
    EditorialTheme,
    SAFE_STAGE_9X16,
    aa_canvas as aa_shapes,
    cap_center_y,
    draw_caesura_slide,
    draw_citation_rule,
    draw_text as draw_str,
    draw_text_block as draw_block,
    font_metrics,
    get_gif_clip,
    measure_text as measure_str,
    paste_gif,
    rgba,
    strike_rect,
    vec_arrow_h as draw_arrow_h,
    vec_check as draw_check,
    vec_cross as draw_cross,
    vec_neq as draw_neq,
    wrap_text as wrap_poster,
    xheight_y as strikethrough_y,
)

# `films/prayer` Swiss Constructivist palette (warm archival bone + jet + vermilion + emerald)
BONE = (244, 241, 232)
BONE_STAGE = (238, 234, 223)
BONE_DIM = (224, 219, 206)
JET = (14, 14, 16)
JET_CARD = (26, 28, 34)
VERM = (224, 60, 38)
EMER = (18, 128, 106)
STONE = (132, 126, 116)
STONE_MUTED = (158, 152, 142)
STONE_DARK = (164, 168, 178)
RULE_LIGHT = (206, 200, 188)
RULE_DARK = (46, 48, 56)

SPLIT_X = 856
RX0, RX1 = 916, 1860
RW = RX1 - RX0
RCX = (RX0 + RX1) // 2

PRAYER_THEME = EditorialTheme(
    bg_prose=BONE,
    bg_stage=BONE_STAGE,
    ink=JET,
    ink_past=STONE_MUTED,
    ink_cite=STONE,
    accent=VERM,
    rule=RULE_LIGHT,
    slide_bg=JET,
    slide_fg=BONE,
    split_x=SPLIT_X,
    stage_pad_x=60,
)

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')


def paste_animated_gif(im, d, filename, t_anim, x0, y0, x1, y1, border_col=JET, border_w=4, dim=1.0, start_s=0.0, end_s=None):
    """Composite the frame of `assets/<filename>` at `t_anim` seconds inside `[x0, y0, x1, y1]`."""
    p = filename if os.path.isabs(filename) else os.path.join(ASSETS_DIR, filename)
    paste_gif(
        im, d, p, t_anim, (x0, y0, x1, y1),
        fit='cover', border_col=border_col, border_w=border_w, dim=dim, matte_col=BONE_STAGE,
        start_s=start_s, end_s=end_s,
    )


def draw_chapter_slide(im, d, t, t0, statement):
    draw_caesura_slide(im, d, t, t0, statement, theme=PRAYER_THEME)


def draw_cite(im, d, cite_txt, alpha=255):
    draw_citation_rule(im, d, cite_txt, RX0, RX1, y_rule=984, theme=PRAYER_THEME, alpha=alpha)


class DiptychScene(_BaseDiptychScene):
    theme = PRAYER_THEME
