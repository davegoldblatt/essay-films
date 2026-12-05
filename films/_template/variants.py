"""Ten escalating-variance audition cuts (`./film <name> variants`) on the essay's crux beat.

Workflow:
  1. Build V01..V10 on the essay's single crux moment, climbing from low variance (V01 canonical desk)
     to extreme variance (V10 wildcard world, surface, or formal inversion).
  2. Name each variant's `pitch` and its best standalone invention (`stealable`).
  3. Run `./film <name> variants --sheets`, inspect `stills/variants/board.jpg`, then run
     `./film <name> variants --jobs 4` and STOP so Dave can watch `out/variants/REVIEW-variants.html`,
     pick the winning base, and choose favorite parts to graft from the runners-up.
"""
from base import *

INK, RED, CHALK, CYAN = (54, 54, 62), (198, 44, 34), (238, 235, 226), (176, 218, 248)


class V01(Base):
    name, slug, variance = 'v01', 'CANONICAL DESK', 1
    pitch = 'Warm walnut desk: stamped claim answered by a red marker margin question.'
    stealable = 'Green stamp thump answered half a beat later by a hand-drawn red question.'
    rect, tod = (-1400, -850, 1400, 850), 0.25

    def build(s):
        card = P.card(1, 'CLAIM', 'verified complete by machine check', s=1.8, w=520, h=300)
        mark = P.stamp_mark('CHECKED', size=44, s=1.5)
        c1 = s.cap('c1', 'A machine stamp tells you that the theorem holds.')
        s.mv(card, c1 + 0.3, 0.55, (1250, 220, 12), (-90, -50, -3), snd='paper')
        s.stamp(c1 + 1.5, mark, 40, 35, rot=-8)
        c2 = s.cap('c2', 'A person still circles the step that makes it true.')
        s.point(c2, -60, -40, 1.18)
        s.stroke(c2 + 0.35, 0.75, Stroke([p_ellipse(-90, -62, 195, 28, amp=3, seed=2)], RED, 6), tool='marker')
        s.hold('end', 0.8)
        s.key(0, -110, -40, 1.02)
        s.key(s.dur, -40, -40, 1.22)


class V02(Base):
    name, slug, variance = 'v02', 'MACRO PENCIL', 2
    pitch = 'Tight 1.45x morning daylight crop on lined paper fiber as pencil builds the missing step.'
    stealable = '1.45x macro camera where pencil grain and paper texture fill the screen.'
    rect, tod = (-1400, -850, 1400, 850), 0.78

    def build(s):
        im, _ = P.lined_pad(760, 860, 1.4)
        s.bake(-1, with_shadow(from_pil(im, 1.4, 0, 0), 12, 0.45), -380, -420, -2)
        c1 = s.cap('c1', 'The printout gives the answer on line one.')
        s.write(c1 + 0.25, 1.4, HandText('step 1 -> ??? -> QED', 'hand_b', 64, INK), -250, -140, -2, tool='pencil')
        c2 = s.cap('c2', 'Understanding lives in the bridge penciled underneath.')
        s.point(c2, -20, -20, 1.48)
        s.write(c2 + 0.3, 1.5, HandText('why the middle holds', 'hand_b', 72, RED), -240, -15, -2, tool='marker')
        s.hold('end', 0.8)
        s.key(0, -40, -80, 1.36)
        s.key(s.dur, -10, -10, 1.50)


class V03(Base):
    name, slug, variance = 'v03', 'FAROCKI DIPTYCH', 3
    pitch = 'Locked wide two-column frame: cold stamped sheet on the left, live hand notes on the right.'
    stealable = 'Locked side-by-side comparison frame with zero camera drift between machine and hand.'
    rect, tod = (-1500, -900, 1500, 900), 0.48

    def build(s):
        sh_im, _ = P.sheet(640, 740, 1.2, seed=4)
        pad_im, _ = P.lined_pad(640, 740, 1.2)
        s.bake(-1, with_shadow(from_pil(sh_im, 1.2, 0, 0), 12, 0.5), -740, -390, 0)
        s.bake(-1, with_shadow(from_pil(pad_im, 1.2, 0, 0), 12, 0.5), 100, -390, 0)
        mark = P.stamp_mark('VERIFIED', size=46, s=1.4)
        c1 = s.cap('c1', 'Put the verified sheet and the blank pad inside one frame.')
        s.stamp(c1 + 0.35, mark, -420, -40, rot=-6)
        c2 = s.cap('c2', 'Only the right-hand side teaches you what breaks next.')
        s.write(c2 + 0.3, 1.6, HandText('what if x < 0?', 'hand_b', 74, RED), 210, -80, 0, tool='marker')
        s.hold('end', 0.8)
        s.key(0, 0, -30, 0.88)
        s.key(s.dur, 0, -30, 0.88)


class V04(Base):
    name, slug, variance = 'v04', 'POWERS PULLOUT', 4
    pitch = 'Starts tight on 1 card, then pulls wide to reveal a waiting row of unchecked siblings.'
    stealable = 'Continuous zoom-out from 1 concrete artifact to the full queue waiting beside it.'
    rect, tod = (-1650, -950, 1650, 950), 0.38

    def build(s):
        for i in range(5):
            lbl = 'CASE 0%d' % (i + 1)
            c = P.card(i + 1, lbl, 'awaiting human review', s=1.5, w=300, h=210)
            s.bake(-1, c, -680 + i * 340, -50, (-2 if i % 2 == 0 else 2))
        mark = P.stamp_mark('CHECKED', size=36, s=1.4)
        c1 = s.cap('c1', 'Checking one case by hand feels manageable up close.')
        s.stamp(c1 + 0.3, mark, -680, -30, rot=-7)
        c2 = s.cap('c2', 'Then the camera pulls back to the rest of the queue.')
        s.point(c2, 0, -40, 0.84, lead=0.25, dur=0.9)
        s.hold('end', 0.9)
        s.key(0, -680, -50, 1.38)
        s.key(s.dur, 0, -40, 0.82)


class V05(Base):
    name, slug, variance = 'v05', 'DARK LAMP RELAY', 5
    pitch = 'Opens in pitch blackness; the plastic lamp switch clicks on to reveal the finished verdict.'
    stealable = 'Sound-first lamp switch in darkness 0.8s before the desk becomes visible.'
    rect, fin, tod = (-1450, -880, 1450, 880), 0.0, 0.0

    def build(s):
        card = P.card(1, 'VERDICT', 'arrived overnight while the room was dark', s=1.6, w=540, h=300)
        s.bake(-1, card, 0, -50, -2)
        s.bake(-1, P.stamp_mark('APPROVED', size=44, s=1.4), 50, 20, -9)
        s.hold('dark', 0.9)
        s.snd(0.65, 'lamp')
        c1 = s.cap('c1', 'The answer is already stamped when you turn on the lamp.')
        c2 = s.cap('c2', 'Now try explaining why you trust it.')
        s.stroke(c2 + 0.35, 0.65, Stroke([p_line(-180, 95, 180, 88, amp=3, seed=5)], RED, 7), tool='marker')
        s.hold('end', 0.8)
        s.key(0, 0, -40, 1.06)
        s.key(s.dur, 0, -40, 1.16)

    def lamp_gain(s, t):
        return 0.0 if t < 0.65 else 1.0


class V06(Base):
    name, slug, variance = 'v06', 'SWISS PAPER', 6
    pitch = 'Leaves the wooden desk for stark cotton drafting paper with bold black-and-red hierarchy.'
    stealable = 'Stark cotton-paper world (`surface="paper"`) with zero wood clutter and bold red slashes.'
    surface, rect, tod = 'paper', (-1500, -900, 1500, 900), 0.90

    def build(s):
        s.bake(-1, text('VERIFIED != UNDERSTOOD', 'disp', 92, (28, 28, 30), anchor='c'), 0, -145, 0)
        c1 = s.cap('c1', 'Strip away the desk until only the distinction remains.')
        s.stroke(c1 + 0.35, 0.55, Stroke([p_line(-450, -68, 450, -68, amp=2, seed=7)], RED, 8), tool='marker')
        c2 = s.cap('c2', 'A proof checks the boundary; intuition steers the next question.')
        s.write(c2 + 0.3, 1.5, HandText('steer the next question', 'hand_b', 82, RED), -290, 20, 0, tool='marker')
        s.hold('end', 0.8)
        s.key(0, 0, -40, 0.96)
        s.key(s.dur, 0, -35, 1.04)


class V07(Base):
    name, slug, variance = 'v07', 'AUDIT LEDGER', 7
    pitch = 'Ruled accounting ledger surface paired with a live top-right deficit counter.'
    stealable = 'Ruled margin ledger (`surface="ledger"`) synchronized with a ticking top-right HUD counter.'
    surface, rect, tod = 'ledger', (-1500, -900, 1500, 900), 0.84
    gauge_label = 'UNREAD PROOFS'

    def build(s):
        s.bake(-1, text('LEDGER OF ACCEPTED CLAIMS', 'mono_b', 34, INK, anchor='c'), 0, -240, 0)
        c1 = s.cap('c1', 'Every accepted proof enters the ledger in a millisecond.')
        s.t_tick = c1 + 0.4
        s.write(c1 + 0.35, 1.4, HandText('01  bound holds  [ok]', 'hand_b', 66, INK), -380, -130, 0, tool='pen')
        c2 = s.cap('c2', 'The unread backlog in the corner keeps climbing anyway.')
        s.write(c2 + 0.35, 1.3, HandText('02  mechanism uninspected', 'hand_b', 66, RED), -380, -20, 0, tool='marker')
        s.hold('end', 0.8)
        s.key(0, -60, -70, 1.02)
        s.key(s.dur, -40, -60, 1.10)

    def gauge_at(s, t):
        if t < s.t_tick:
            return ('001', False)
        n = min(722, 1 + int((t - s.t_tick) * 180))
        return ('%03d' % n, n > 100)


class V08(Base):
    name, slug, variance = 'v08', 'INVERTED AFTERMATH', 8
    pitch = 'Inverted chronology: opens on the finished pile of stamped sheets and digs out the first note.'
    stealable = 'Inverted chronology that starts inside the finished pile instead of empty wood.'
    rect, tod = (-1550, -920, 1550, 920), 0.18

    def build(s):
        rng = np.random.default_rng(19)
        for i in range(9):
            im, _ = P.sheet(460, 320, 1.0, seed=30 + i)
            sp = with_shadow(from_pil(im, 1.0), 10, 0.45)
            s.bake(-1, sp, int(rng.integers(-420, 420)), int(rng.integers(-220, 140)), float(rng.uniform(-16, 16)))
        note = P.card(0, 'QUESTION', 'why did step 3 work?', s=1.5, w=360, h=220)
        c1 = s.cap('c1', 'Start at the end, when the table is already buried in answers.')
        c2 = s.cap('c2', 'One human question dropped on top reframes the whole stack.')
        s.drop(note, c2 + 0.3, 0, -25, rot=-4, dur=0.42, snd='slap')
        s.hold('end', 0.9)
        s.key(0, 0, -30, 0.92)
        s.key(s.dur, 0, -25, 1.14)


class V09(Base):
    name, slug, variance = 'v09', 'BLUEPRINT CIRCUIT', 9
    pitch = 'Prussian blueprint grid mapping the argument as a live spatial circuit with a red bypass.'
    stealable = 'Blueprint coordinate grid (`surface="blueprint"`) showing an institutional shortcut visually.'
    surface, rect, tod = 'blueprint', (-1500, -900, 1500, 900), 0.72

    def build(s):
        s.bake(-1, text('[INPUT]', 'mono_b', 36, CHALK, anchor='c'), -460, -40, 0)
        s.bake(-1, text('[UNDERSTAND]', 'mono_b', 36, CYAN, anchor='c'), 0, -40, 0)
        s.bake(-1, text('[DEPLOY]', 'mono_b', 36, CHALK, anchor='c'), 460, -40, 0)
        c1 = s.cap('c1', 'Draw the workflow as a circuit across three stations.')
        s.stroke(c1 + 0.3, 0.6, Stroke([p_line(-350, -40, -170, -40, amp=2, seed=3)], CHALK, 5), tool='pen')
        c2 = s.cap('c2', 'Cheap verification wires an express arc straight over the middle.')
        s.stroke(c2 + 0.35, 0.85, Stroke([p_arc(-450, -82, 450, -82, 95, amp=3, seed=8)], RED, 7), tool='marker')
        s.hold('end', 0.9)
        s.key(0, 0, -60, 0.96)
        s.key(s.dur, 0, -70, 1.05)


class V10(Base):
    name, slug, variance = 'v10', 'SLATE GUTTER', 10
    pitch = 'High-variance wildcard: dark slate chalkboard with a 1.4s silent gutter hold before the turn.'
    stealable = 'Dark slate world (`surface="slate"`) with a 1.4s silent gutter hold before the punchline.'
    surface, rect, tod = 'slate', (-1500, -900, 1500, 900), 0.62

    def build(s):
        c1 = s.cap('c1', 'Write the score on black slate and let the room go quiet.')
        s.write(c1 + 0.3, 1.3, HandText('verified: 100%', 'hand_b', 86, CHALK), -260, -150, 0, tool='pencil')
        s.breath('gutter', 1.4)
        c2 = s.cap('c2', 'Zero percent of the room can explain why.')
        s.write(c2 + 0.3, 1.3, HandText('understood: 0%', 'hand_b', 86, RED), -260, -25, 0, tool='marker')
        s.hold('end', 0.9)
        s.key(0, 0, -60, 1.04)
        s.key(s.dur, 0, -50, 1.15)


def variants():
    return [V01, V02, V03, V04, V05, V06, V07, V08, V09, V10]
