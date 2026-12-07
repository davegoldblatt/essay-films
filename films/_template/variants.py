"""Ten escalating-variance audition cuts (`./film <name> variants`) on the essay's crux beat.

IMPORTANT — DO NOT CLONE AEON:
  `Desk` (`essayfilm/desk.py`) and `props.py`'s rubber stamps, Post-its, walnut wood, and lamp vignette
  were built specifically for `films/aeon` because THAT essay was about papers dumped on a table.
  At most 2-3 variants may test `Desk`; build the rest directly on `engine.Scene` around THIS essay's own
  nouns and form (print typography, editorial charts, split scoreboards, kinetic poster type, live terminals,
  mechanical instruments, maps, state diagrams, or stark black-box staging).
  `./film <name> variants --audit` enforces `Desk` and prop-kit diversity automatically.
"""
import numpy as np, cv2
from PIL import Image, ImageDraw
from essayfilm.engine import *
from base import Base, P


class _CanvasScene(Scene):
    """Lightweight flat-lit `engine.Scene` base with zero `Aeon` desk vignette, wood, or HUD."""
    bg = (245, 242, 234)
    diegetic_text = False

    def pre(self):
        self.draws = []

    def frame(self, t):
        im = Image.new('RGB', (W, H), self.bg)
        d = ImageDraw.Draw(im)
        self.paint(im, d, t)
        fr = np.asarray(im, dtype=np.uint8).copy()
        if not self.diegetic_text:
            self.captions(fr, t)
        return fr

    def paint(self, im, d, t):
        pass


class V01(_CanvasScene):
    name, slug, variance = 'v01', 'EDITORIAL PRINT', 1
    pitch = 'Clean sunlit editorial book page where verses set directly on rag paper with crimson rubric marks.'
    stealable = 'Diegetic book-page typography with zero subtitle strip and crisp crimson margin rubrics.'
    bg, diegetic_text = (246, 241, 229), True

    def build(s):
        c1 = s.cap('c1', 'A machine check proves that the claim holds.')
        c2 = s.cap('c2', 'Understanding is knowing what breaks next.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c1 + 0.1, 'paper', vol=0.7)
        s.snd(c2 + 0.1, 'tick', vol=0.8)
        s.t2 = c2

    def paint(s, im, d, t):
        d.rectangle([180, 120, W - 180, H - 120], outline=(195, 186, 170), width=2)
        d.text((240, 175), 'SECTION I  /  THE CRUX', font=font('mono_b', 20), fill=(165, 48, 38))
        d.text((240, 290), 'A machine check proves that the claim holds.', font=font('serif_b', 54), fill=(24, 24, 28))
        if t >= s.t2:
            d.text((320, 430), 'Understanding is knowing what breaks next.', font=font('serif_i', 54), fill=(165, 48, 38))


class V02(_CanvasScene):
    name, slug, variance = 'v02', 'DATA CHART', 2
    pitch = 'Clean FT/Economist cream chart where a teal progress bar surges past a movable crimson target line.'
    stealable = 'Data-journalism bar chart whose crimson target line physically shifts right when crossed.'
    bg = (250, 246, 238)

    def build(s):
        c1 = s.cap('c1', 'Set a clear threshold on a clean axis.')
        c2 = s.cap('c2', 'Watch the goalpost slide the instant the bar crosses it.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c1 + 0.2, 'tick', vol=0.8)
        s.snd(c2 + 0.3, 'slide', dur=0.6, vol=0.8)
        s.t2 = c2

    def paint(s, im, d, t):
        u = eo(seg(t, s.t2, s.t2 + 0.8), 3)
        for gx in range(220, 1701, 370):
            d.line([(gx, 240), (gx, 660)], fill=(216, 208, 194), width=2)
        d.rounded_rectangle([220, 390, 220 + int(120 + 1280 * u), 510], radius=8, fill=(15, 118, 110))
        bar_x = int(960 + 620 * eo(seg(t, s.t2 + 0.25, s.t2 + 0.95), 3))
        d.line([(bar_x, 220), (bar_x, 680)], fill=(200, 50, 40), width=6)
        d.text((bar_x - 70, 180), 'TARGET BAR', font=font('mono_b', 22), fill=(200, 50, 40))


class V03(_CanvasScene):
    name, slug, variance = 'v03', 'SPLIT SCOREBOARD', 3
    pitch = '50/50 vertical split screen: calm alabaster facts on the left, cycling obsidian counter on the right.'
    stealable = '50/50 light-vs-dark split isolating steady empirical facts from a cycling counter.'
    bg, diegetic_text = (242, 244, 247), True

    def build(s):
        c1 = s.cap('c1', 'Left side: one verified empirical fact.')
        c2 = s.cap('c2', 'Right side: the standard updates three times in five seconds.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c2 + 0.2, 'tick', vol=0.9)
        s.snd(c2 + 0.8, 'tick', vol=0.9)
        s.t2 = c2

    def paint(s, im, d, t):
        d.rectangle([W // 2, 0, W, H], fill=(17, 19, 24))
        d.text((120, 220), 'FACT', font=font('mono_b', 24), fill=(90, 96, 108))
        d.text((120, 310), '97.0%', font=font('disp', 168), fill=(20, 24, 30))
        n = 1 + int(seg(t, s.t2, s.t2 + 1.4) * 3)
        d.text((W // 2 + 120, 220), f'STANDARD v{n}.0', font=font('mono_b', 24), fill=(226, 78, 54))
        d.text((W // 2 + 120, 340), 'MOVED AGAIN', font=font('disp', 108), fill=(242, 239, 230))


class V04(_CanvasScene):
    name, slug, variance = 'v04', 'KINETIC POSTER', 4
    pitch = 'Saul Bass flat geometric blocks in bone, jet black, and vermilion where words shove prior blocks aside.'
    stealable = 'Full-bleed kinetic poster typography that inverts the screen palette on the rhetorical turn.'
    bg, diegetic_text = (245, 243, 236), True

    def build(s):
        c1 = s.cap('c1', 'BOLD CLAIM IN BLACK.')
        c2 = s.cap('c2', 'OVERTAKEN BY THE TURN.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c1 + 0.1, 'slap', vol=0.9)
        s.snd(c2 + 0.1, 'clack', vol=1.1)
        s.t2 = c2

    def paint(s, im, d, t):
        u = eo(seg(t, s.t2, s.t2 + 0.45), 3)
        split = int(W * (1.0 - u))
        d.rectangle([split, 0, W, H], fill=(223, 59, 36))
        d.text((110 - int(500 * u), 380), 'IMPOSSIBLE.', font=font('disp', 156), fill=(16, 16, 18))
        if u > 0.02:
            d.text((split + 110, 380), 'OBVIOUS.', font=font('disp', 156), fill=(248, 245, 238))


class V05(_CanvasScene):
    name, slug, variance = 'v05', 'DARK TERMINAL', 5
    pitch = 'Crisp dark-mode CI terminal streaming green build passes on the left and inline red comments on the right.'
    stealable = 'Live monospace CI log where every green [PASS] triggers an instant red review excuse.'
    bg = (13, 17, 23)

    def build(s):
        c1 = s.cap('c1', 'Every green test pass streams down the build log.')
        c2 = s.cap('c2', 'Every pass spawns a fresh objection in the margin.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c1 + 0.2, 'tick', vol=0.7)
        s.snd(c2 + 0.2, 'tick', vol=0.8)
        s.t2 = c2

    def paint(s, im, d, t):
        d.rounded_rectangle([90, 90, W - 90, H - 220], radius=14, fill=(22, 27, 34), outline=(48, 54, 61), width=2)
        d.text((140, 150), '[PASS] kernel_verify_all (0 errors)', font=font('mono_b', 30), fill=(63, 185, 80))
        if t >= s.t2:
            d.text((140, 240), '// review: benchmark is saturated anyway', font=font('mono_b', 30), fill=(248, 81, 73))


class V06(Base):
    name, slug, variance = 'v06', 'TACTILE DESK', 6
    pitch = 'Optional tactile desk world: reserve Desk strictly for essays whose own nouns are paper and hand tools.'
    stealable = '1.35x macro camera push onto handwritten pencil grain over warm paper stock.'
    rect, tod = (-1450, -880, 1450, 880), 0.65

    def build(s):
        im, _ = P.sheet(680, 440, 1.3, seed=5)
        s.bake(-1, with_shadow(from_pil(im, 1.3), 12, 0.45), 0, -60, -2)
        c1 = s.cap('c1', 'Use a physical desk only when the essay talks about paper and ink.')
        s.write(c1 + 0.3, 1.3, HandText('why does step 3 hold?', 'hand_b', 64, (40, 40, 48)), -240, -90, -2, tool='pencil')
        c2 = s.cap('c2', 'Otherwise build a visual system native to the piece.', lead=0.4)
        s.point(c2, 0, -50, 1.32)
        s.hold('end', 0.8)
        s.key(0, 0, -60, 1.02)
        s.key(s.dur, 0, -50, 1.35)


class V07(_CanvasScene):
    name, slug, variance = 'v07', 'VERNIER GAUGE', 7
    pitch = 'Anodized gunmetal precision Vernier gauge whose brass target jaw ratchets away before contact.'
    stealable = 'Mechanical Vernier gauge whose target marker ratchets rightward on a crisp wooden tick.'
    bg = (27, 31, 36)

    def build(s):
        c1 = s.cap('c1', 'The needle advances toward the threshold.')
        c2 = s.cap('c2', 'A ratchet clicks and moves the jaw out of reach.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c2 + 0.15, 'tick', vol=1.1)
        s.t2 = c2

    def paint(s, im, d, t):
        d.rectangle([180, 420, 1740, 480], fill=(58, 64, 72))
        for x in range(220, 1701, 74):
            d.line([(x, 385), (x, 420)], fill=(210, 206, 196), width=2)
        needle_x = int(320 + 720 * eo(seg(t, 0.2, s.t2 + 0.2), 2))
        jaw_x = int(1060 + 460 * eo(seg(t, s.t2 + 0.15, s.t2 + 0.55), 3))
        d.polygon([(needle_x, 480), (needle_x - 18, 560), (needle_x + 18, 560)], fill=(48, 214, 142))
        d.rounded_rectangle([jaw_x - 24, 300, jaw_x + 24, 500], radius=6, fill=(214, 172, 84))


class V08(_CanvasScene):
    name, slug, variance = 'v08', 'VECTOR RADAR MAP', 8
    pitch = 'Dark-navy vector transit radar zooming from glowing city polygons down to a single street block.'
    stealable = 'Vector radar zoom from macro network nodes down to one street-level anomaly.'
    bg = (10, 19, 34)

    def build(s):
        c1 = s.cap('c1', 'Fifteen glowing network zones span the map.')
        c2 = s.cap('c2', 'Zoom down to the one block nobody wants to admit using.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c1 + 0.2, 'tick', vol=0.8)
        s.snd(c2 + 0.25, 'whoosh', dur=0.5, vol=0.7)
        s.t2 = c2

    def paint(s, im, d, t):
        for gx in range(0, W, 120):
            d.line([(gx, 0), (gx, H)], fill=(24, 42, 68), width=1)
        for gy in range(0, H, 120):
            d.line([(0, gy), (W, gy)], fill=(24, 42, 68), width=1)
        r = int(70 + 180 * eo(seg(t, s.t2, s.t2 + 0.7), 3))
        d.ellipse([W // 2 - r, 430 - r, W // 2 + r, 430 + r], outline=(16, 185, 129), width=4)


class V09(_CanvasScene):
    name, slug, variance = 'v09', 'STATE FLOWCHART', 9
    pitch = 'Clean pale-grey engineering state diagram where both branches route into the same sink node.'
    stealable = 'Pre-wired state diagram proving visually that every outcome routes to the same verdict.'
    bg = (236, 238, 241)

    def build(s):
        c1 = s.cap('c1', 'Wire both branches of the test up front.')
        c2 = s.cap('c2', 'Every arrow still lands in the exact same box.', lead=0.4)
        s.hold('end', 0.8)
        s.snd(c1 + 0.2, 'tick', vol=0.8)
        s.snd(c2 + 0.25, 'clack', vol=0.9)
        s.t2 = c2

    def paint(s, im, d, t):
        for cx, lbl in ((560, 'BRANCH A'), (1360, 'BRANCH B')):
            d.rounded_rectangle([cx - 180, 210, cx + 180, 310], radius=12, fill=(255, 255, 255), outline=(60, 66, 76), width=3)
            d.text((cx - 85, 242), lbl, font=font('mono_b', 28), fill=(24, 28, 34))
            d.line([(cx, 310), (W // 2, 500)], fill=(200, 50, 40), width=5)
        lbl_sink = 'MY CREDIT' if t >= s.t2 + 0.3 else 'REJECTED'
        d.rounded_rectangle([W // 2 - 220, 500, W // 2 + 220, 610], radius=12, fill=(24, 28, 34))
        d.text((W // 2 - 115, 532), lbl_sink, font=font('disp', 48), fill=(248, 245, 238))


class V10(_CanvasScene):
    name, slug, variance = 'v10', 'BLACK BOX GUTTER', 10
    pitch = 'Pure black theatre void: tiny left-margin machine telemetry, a 1.5s silent hold, and one centered line.'
    stealable = 'Stark black void with tiny margin telemetry and a 1.5s silent gutter hold before the turn.'
    bg, diegetic_text = (5, 5, 6), True

    def build(s):
        c1 = s.cap('c1', 'Let the telemetry stack quietly in the margin.')
        s.hold('gutter', 1.5)
        c2 = s.cap('c2', 'Let silence set up the turn.', dur=2.4)
        s.hold('end', 0.8)
        s.snd(c1 + 0.15, 'tick', vol=0.6)
        s.t2 = c2

    def paint(s, im, d, t):
        d.text((90, 140), 'verified: 100%\nsorries:  0\narr:      $33B', font=font('mono', 22), fill=(110, 120, 132))
        if t < s.t2 - 1.2:
            d.text((540, 480), 'Let the telemetry stack quietly in the margin.', font=font('serif', 46), fill=(236, 232, 222))
        elif t >= s.t2:
            d.text((680, 480), 'You are welcome.', font=font('serif_i', 56), fill=(246, 242, 232))


def variants():
    return [V01, V02, V03, V04, V05, V06, V07, V08, V09, V10]
