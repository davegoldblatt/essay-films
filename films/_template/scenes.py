"""The scenes. One class per scene; film.py lists them in running order.

These two scenes use most of what the desk can do. Render them once, read them, then replace them with your own."""
from base import *

INK, RED = (62, 62, 70), (198, 44, 34)


class S01(Base):
    name, slug = 's01', 'THE CLAIM'         # name is the render's file name; slug is the label top left
    rect = (-1400, -850, 1400, 850)         # wide enough for cx=-260 at zoom 0.90 without mirroring at the left edge
    fin = 0.0                               # no fade in: this scene opens dark and the lamp clicks on
    tod = 0.0                               # time of day: 0 is night under the lamp, 1 is morning with the lamp off

    def build(s):
        # 1. What is already on the desk when the scene opens: bake it at t = -1.
        im, _ = P.lined_pad(620, 800, 1.0)
        pad = with_shadow(from_pil(im, 1.0, 0, 0), 12, 0.5)           # anchor at the pad's top left corner
        s.bake(-1, pad, -1050, -430, -4)

        # 2. The timeline. cap() and hold() move a clock forward and return the moment they start.
        s.hold('dark', 1.2)
        s.snd(0.8, 'lamp')
        c1 = s.cap('c1', 'Every scene opens with a sentence from the essay, trimmed to fit two lines.')
        c2 = s.cap('c2', 'Then one thing happens on the desk that shows what the sentence means.')

        # 3. What happens, pinned to those moments. Positions are desk units: 1 unit is 1 pixel at zoom 1, (0, 0) is the centre.
        im, _ = P.sheet(900, 560, 1.0, seed=11)
        page = with_shadow(from_pil(im, 1.0, 0, 0), 12, 0.5)
        ox, oy, r = -300, -310, 3
        s.mv(page, c1 + 0.4, 0.8, (ox + 900, oy + 760, 16), (ox, oy, r), snd='slide')     # from off screen to its place; baked when it lands
        x, y = loc(ox, oy, r, 90, 110)                                                    # a point on the page, in desk units
        s.write(c2 + 0.3, 2.0, HandText('one idea per scene', 'hand_b', 92, INK), x, y, r)
        a, b = loc(ox, oy, r, 90, 250), loc(ox, oy, r, 700, 238)
        s.stroke(c2 + 2.6, 0.5, Stroke([p_line(*a, *b, amp=3, seed=1)], RED, 7), tool='marker')
        s.hold('end', 1.0)

        # 4. The camera: point() leads the eye half a beat before a caption; key() sets explicit waypoints.
        s.key(0, -260, -40, 0.90)
        s.point(c2, 120, -40, 1.0)
        s.key(s.dur, 150, -30, 1.07)

    def lamp_gain(s, t):                    # the lamp is off until the switch sound
        return 0.0 if t < 0.8 else 1.0


class S02(Base):
    name, slug, fin, fout = 's02', 'THE CHECK', 0.5, 0.5
    tod = 0.35                              # a little later: the light is warmer and wider

    def build(s):
        card = P.card(1, 'CLAIM', 'printed, complete, waiting for a verdict', s=2.0, w=520, h=320)     # anchored at its centre
        mark = P.stamp_mark('CHECKED', size=44, s=1.5)
        c1 = s.cap('c1', 'Printed things slide in. A stamp is a verdict, and it lands with a thump.')
        s.mv(card, c1 + 0.3, 0.6, (1500, 260, 14), (-120, -60, -3), snd='paper')
        s.t_stamp = c1 + 2.6
        s.stamp(s.t_stamp, mark, 20, 40, rot=-8)
        c2 = s.cap('c2', 'A person answers by hand: a circle, an underline, a note in the margin.')
        s.stroke(c2 + 0.4, 0.9, Stroke([p_ellipse(-120, -72, 200, 30, amp=3, seed=3)], RED, 6), tool='marker')
        s.write(c2 + 1.6, 1.3, HandText('says who?', 'hand_b', 60, RED), -356, -22, -5, tool='marker')
        s.breath('end', 1.2)
        s.key(0, 40, -40, 1.25)
        s.key(s.dur, 80, -60, 1.36)

    def gauge_at(s, t):                     # the readout top right: (text, highlighted)
        return ('1', True) if t >= s.t_stamp else ('0', False)
