"""Act two and three: the curve, the pipeline, the dominoes, the premise, the coda. S09 to S16."""
from base import *
from scenes_a import PENC, GRN, acc, tape, shadow_rect

INKB = (28, 62, 170)


class Late(Base):
    """after the dam breaks the gauge reads 0.70, in green"""

    def gauge_at(s, t):
        return ('0.70', True)


# ---------------------------------------------------------------- S09 curve
CX = lambda yr: 170 + (yr - 2022) / 5.5 * 1430
CY = lambda v: 70 + (1.03 - v) / (1.03 - 0.66) * 760
PTS = [('GPT-3.5', 2022.2, 0.987), ('GPT-4', 2023.2, 0.913), ('', 2023.9, 0.909), ('', 2024.4, 0.904), ('', 2025.1, 0.876),
       ('', 2025.3, 0.902), ('GPT-5', 2025.6, 0.893), ('', 2025.95, 0.888), ('', 2026.1, 0.871), ('GPT-5.5', 2026.3, 0.847),
       ('', 2026.55, 0.828), ('GPT-6 Astra', 2026.7, 0.783), ('', 2026.88, 0.761)]
LOFF = {'GPT-3.5': (18, 30, 'bl'), 'GPT-4': (8, -12, 'bl'), 'GPT-4.5': (-14, 10, 'tr'), 'GPT-5': (0, -16, 'bc'), 'GPT-5.5': (20, -2, 'bl'),
        'GPT-6 Astra': (22, 4, 'bl')}
FRONT = [(2022.2, .987), (2023.2, .913), (2024.4, .904), (2025.1, .876), (2026.1, .871), (2026.3, .847), (2026.55, .828),
         (2026.7, .783), (2026.88, .761), (2026.96, .732)]


def chart_sheet(s=1.3):
    w, h = 1700, 960
    im, d = P.sheet(w, h, s, seed=51, tint=(230, 233, 226))
    k = s
    for i in range(23):
        x = CX(2022 + i * 0.25)
        d.line([(x * k, CY(1.03) * k), (x * k, CY(0.66) * k)], fill=(96, 150, 170, 150 if i % 4 == 0 else 60), width=max(1, int(k * (1.6 if i % 4 == 0 else 1))))
    for i in range(19):
        v = 1.02 - i * 0.02
        y = CY(v)
        major = i % 5 == 1
        d.line([(CX(2022) * k, y * k), (CX(2027.5) * k, y * k)], fill=(96, 150, 170, 150 if major else 60), width=max(1, int(k * (1.6 if major else 1))))
        if major:
            P.paste(im, text('%.2f' % v, 'mono_b', 26, (60, 70, 84), s=s, anchor='cr'), (CX(2022) - 16) * k, y * k)
    for yr in range(2022, 2028):
        P.paste(im, text(str(yr), 'mono_b', 26, (60, 70, 84), s=s, anchor='tc'), CX(yr) * k, (CY(0.66) + 12) * k)
    d.line([(CX(2022) * k, CY(1.03) * k), (CX(2022) * k, CY(0.66) * k), (CX(2027.5) * k, CY(0.66) * k)], fill=(40, 50, 64, 255), width=int(2.5 * k))
    P.paste(im, text('PRETRAINING LOG-PERPLEXITY', 'mono_b', 27, (40, 50, 64), s=s, track=1), 190 * k, 20 * k)
    P.paste(im, text('LOWER = MORE CAPABLE', 'mono', 21, (90, 100, 114), s=s, track=1), 1250 * k, 24 * k)
    return with_shadow(from_pil(im, s, 0, 0), 16, 0.5)


def thr_sprite(label, s=1.3, col=(168, 60, 40), right=False):
    w, h = 1430, 46
    im = Image.new('RGBA', (int(w * s), int(h * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in range(0, w, 22):
        d.rectangle([x * s, (h - 4) * s, (x + 12) * s, (h - 1.5) * s], fill=col + (230,))
    P.paste(im, text(label, 'mono_b', 29, col, s=s, track=0.5, anchor='tr' if right else 'tl'), (w - 14 if right else 14) * s, 0)
    return from_pil(im, s, 0, h * s)


def band_sprite(s=1.3):
    w, h = 1430, int(CY(0.68) - CY(0.70))
    im = Image.new('RGBA', (int(w * s), int(h * s)), (214, 60, 44, 56))
    d = ImageDraw.Draw(im)
    for x in range(-h, w, 16):
        d.line([(x * s, h * s), ((x + h) * s, 0)], fill=(198, 44, 34, 120), width=max(1, int(1.5 * s)))
    P.paste(im, text('NEXT RUNG: 0.68 TO 0.70', 'mono_b', 25, (150, 30, 24), s=s, track=0.5), 14 * s, (h / 2 - 16) * s)
    P.paste(im, text('?', 'disp', 40, (150, 30, 24), s=s, anchor='tc'), (CX(2027.25) - CX(2022)) * s, -6 * s)
    return from_pil(im, s, 0, 0)


class S09(Base):
    name, slug, fin = 's09', '0.70 IS NOT JUST VIBES', 0.5
    rect = (-1300, -800, 1300, 800)

    def build(s):
        O = s.O = (-850, -560, -1.5)
        s.bake(-1, chart_sheet(), *O)
        L = s.L = lambda lx, ly: loc(O[0], O[1], O[2], lx, ly)
        c1 = s.cap('c1', "Six days ago, OpenAI Chief Scientist Jakub Pachocki published OpenAI's internal pretraining log-perplexity curve:")
        c2 = s.cap('c2', 'a single number measuring how "surprised" a base model is by the next token. The lower the surprise, the more capable the model.')
        c3 = s.cap('c3', 'Fluent chat showed up around 0.99.')
        c4 = s.cap('c4', 'Multi-step reasoning started paying economic rent around 0.91.')
        c5 = s.cap('c5', 'Offensive cyber and competition math woke up under 0.80,')
        c6 = s.cap('c6', 'and open-problem math kicked in near 0.76, spitting out those 722 math manuscripts.')
        c7 = s.cap('c7', "Pachocki's next rung sits at 0.68 to 0.70. He admits he doesn't know what capabilities emerge there.")
        c8 = s.cap('c8', '0.76 already gives away the plot:')
        c9 = s.cap('c9', "the models are starting to produce answers we can verify in an afternoon and can't understand for years.")
        s.hold('end', 2.0)
        pts = np.array([L(CX(a), CY(b)) for a, b in FRONT])
        s.t0, s.t1 = c1 + 1.2, c2 + 3.0
        s.line = Stroke([pts], (24, 34, 60), 5)
        s.stroke(s.t0, s.t1 - s.t0, s.line, tool=None, snd=False)
        s.snd(s.t0, 'printer', dur=s.t1 - s.t0, vol=0.5)
        s.dots = [(L(CX(a), CY(b)), (a - 2022.2) / (2026.96 - 2022.2), text(n, 'mono_b', 25, (24, 34, 60), s=1.3, anchor=LOFF[n][2]) if n else None, LOFF.get(n)) for n, a, b in PTS]
        s.inl = text('INTERNAL MODEL', 'mono_b', 25, (150, 30, 24), s=1.3, anchor='cr')
        for lab, v, t in (('FLUENT CHAT', 0.99, c3), ('MULTI-STEP REASONING PAYS RENT', 0.91, c4), ('OFFENSIVE CYBER, COMPETITION MATH', 0.80, c5),
                          ('OPEN-PROBLEM MATH', 0.76, c6)):
            x, y = L(CX(2022), CY(v))
            s.mv(thr_sprite(lab, right=v > 0.9), t + 0.3, 0.35, (x, y, O[2]), (x, y, O[2]), lift=0, fade=0.35, snd='tick')
        x, y = L(CX(2022), CY(0.70))
        s.mv(band_sprite(), c7 + 0.4, 0.5, (x, y, O[2]), (x, y, O[2]), lift=0, fade=0.5, snd='tick')
        ext = np.array([L(CX(a), CY(b)) for a, b in ((2026.96, .732), (2027.25, 0.69))])
        dash = [ext[0] + (ext[1] - ext[0]) * np.array([[i / 6.0], [(i + 0.55) / 6.0]]) for i in range(6)]
        s.stroke(c7 + 2.2, 0.9, Stroke(dash, (150, 30, 24), 5), tool=None, snd=False)
        fx, fy = L(CX(2027.25), CY(0.69))
        s.stroke(c8 + 0.2, 0.8, Stroke([p_ellipse(fx, fy, 120, 84, amp=4, seed=5)], P.RED, 10), tool='marker')
        tx, ty = L(200, 400)
        s.write(c8 + 1.3, 1.7, HandText('THIS IS THE FIND OUT PART', 'marker', 54, P.RED), tx, ty, O[2] - 2, tool='marker')
        a0, a1 = L(930, 452), (fx - 128, fy - 6)
        s.stroke(c8 + 3.1, 0.6, Stroke([p_arc(a0[0], a0[1], a1[0], a1[1], -70, amp=4, seed=2),
                                        p_line(a1[0] - 44, a1[1] - 16, a1[0], a1[1], n=8, amp=0), p_line(a1[0] - 26, a1[1] + 34, a1[0], a1[1], n=8, amp=0)], P.RED, 9), tool='marker')
        s.live.append(s.points)
        s.key(0, 0, -30, 0.87)
        s.key(c3, 0, -30, 0.9)
        s.key(c7, 40, 0, 0.96)
        s.key(c7 + 1.8, 200, 70, 1.0)
        s.key(s.dur, 210, 74, 1.05)

    def points(s, fr, C, t):
        f = seg(t, s.t0, s.t1)
        z = zoom_of(C)
        for (p, fx, lab, lo) in s.dots:
            if f >= fx * 0.985:
                q = xf(C, *p)
                cv2.circle(fr, (int(q[0] * 16), int(q[1] * 16)), int(9 * z * 16), (24, 34, 60), -1, cv2.LINE_AA, 4)
                if lab is not None:
                    place(fr, C, lab, p[0] + lo[0], p[1] + lo[1], s.O[2], sh=False)
        if f >= 1:
            p = s.L(CX(2026.96), CY(0.732))
            q = xf(C, *p)
            r = 10 * z
            cv2.rectangle(fr, (int(q[0] - r), int(q[1] - r)), (int(q[0] + r), int(q[1] + r)), (170, 36, 28), -1, cv2.LINE_AA)
            place(fr, C, s.inl, p[0] - 20, p[1] + 2, s.O[2], sh=False)

    def tod_at(s, t):
        return lerp(0.3, 0.45, seg(t, 0, s.dur))


# ---------------------------------------------------------------- S10 pipeline
class S10(Base):
    name, slug, fin, fout = 's10', 'COMPREHENSION SOLD SEPARATELY', 0.5, 0.5
    rect = (-1400, -900, 1400, 800)

    def build(s):
        Y = -210
        cards = [P.card(1, 'GENERATE', 'spit out an answer or a candidate design', seed=1), P.card(2, 'VERIFY', 'check that it actually works in reality', seed=2),
                 P.card(3, 'DEPLOY', 'ship it where real money and lives touch it', seed=3), P.card(4, 'DIFFUSE', 'humans and institutions reorganize around it', seed=4)]
        und = P.card(3, 'UNDERSTAND', 'get a human brain to grasp why the alien thing works', hand=True, seed=5)
        x4, x5 = [-630, -210, 210, 630], [-760, -380, 380, 760]
        c1 = s.cap('c1', 'Back in August, I mapped Astra across four stages: generate, verify, deploy, diffuse.')
        c2 = s.cap('c2', 'Watching Dana prompt Astra to translate an OpenAI proof while Maynard budgets two years to read Lean code')
        c3 = s.cap('c3', 'forces a fifth stage into the middle: understand. Get a human brain to grasp *why* the alien thing works.')
        s.hold('stk', 1.8)
        c5 = s.cap('c5', 'In the real world, nobody waits two years at stage 3 when their rival is jumping straight from stage 2 to stage 4 on Tuesday.')
        c6 = s.cap('c6', 'How fast that jump happens comes down to a simple question:')
        c6b = s.cap('c6b', 'at step 2, are you waiting on physics and biology, or are you waiting on a human?')
        c7 = s.cap('c7', "Even if Aeon hands Eli Lilly the winning Alzheimer's molecule tomorrow morning,")
        c7b = s.cap('c7b', 'you still have to watch real patients age for five years in a Phase III trial,')
        c7c = s.cap('c7c', 'and no amount of compute makes poured concrete cure in ten minutes.')
        c8 = s.cap('c8', 'At 0.70, the dam breaks everywhere verification is already fast once you take human legwork out of the middle.')
        c9 = s.cap('c9', 'Code and math that a server checks in minutes, mysteries where the satellite radar and tax records are already sitting on hard drives,')
        c10 = s.cap('c10', 'and bench experiments where a robotic furnace or a 30-day spinal-fluid test can grade fifty wild guesses before the end of the month.')
        c11 = s.cap('c11', 'Follow the line out twenty-four months without sandbagging, and six specific domino chains fall out.')
        s.hold('end', 0.8)
        s.c8 = c8
        tsh = c3 + 0.2
        rots = [-2, 1.5, -1, 2]
        for i, cd in enumerate(cards):
            tl = c1 + 2.7 + i * 0.62
            s.mv(cd, tl - 0.26, 0.26, (x4[i] + 20, Y - 60, rots[i] + 7, 1.5), (x4[i], Y, rots[i]), bake=False, until=tsh, ease=acc, snd='slap')
            s.mv(cd, tsh, 0.6, (x4[i], Y, rots[i]), (x5[i], Y, rots[i]), lift=0.15, ease=eio, snd='slide' if i == 0 else None)
        s.mv(und, tsh + 0.5, 0.7, (40, 760, 12), (0, Y + 4, -2.5), snd='slide')
        for i, (xx, n) in enumerate(((380, '4'), (760, '5'))):
            bx, by = xx - 170 + 30, Y - 107 + 26
            s.stroke(c3 + 3.4 + i * 0.9, 0.2, Stroke([p_line(bx - 14, by + 10, bx + 16, by - 8, n=8, amp=1)], P.RED, 7), tool='marker', vol=0.6)
            s.write(c3 + 3.7 + i * 0.9, 0.3, HandText(n, 'marker', 46, P.RED), bx + 26, by - 34, -4, tool='marker', vol=0.6)
        ts = s.cue['stk']
        s.mv(P.sticker(['COMPREHENSION', 'SOLD SEPARATELY'], 1.5, size=44), ts + 0.2, 0.24, (60, Y + 90, -22, 1.7), (20, Y + 150, -7), ease=acc, snd='slap', vol=1.3)
        s.shakes.append((ts + 0.44, 6))
        s.stroke(c5 + 3.4, 0.8, Stroke([p_arc(-380, Y - 126, 372, Y - 130, 210, amp=4, seed=3), p_line(322, Y - 180, 374, Y - 128, n=8, amp=0),
                                        p_line(318, Y - 106, 374, Y - 128, n=8, amp=0)], P.RED, 11), tool='marker')
        s.write(c5 + 4.4, 0.8, HandText('TUESDAY', 'marker', 76, P.RED), -160, Y - 440, -3, tool='marker')
        wait = P.stamp_mark('WAIT', P.RED, 36, check=False, s=1.5, seed=2)
        go = P.stamp_mark('GO', P.GREEN, 36, check=True, s=1.5, seed=3)
        slow = [('PHASE III TRIAL', 'FIVE YEARS OF WATCHING PATIENTS AGE', c7b + 0.6), ('POURED CONCRETE', 'NO COMPUTE CURES IT IN TEN MINUTES', c7c + 0.5)]
        fast = [('CODE AND MATH', 'A SERVER CHECKS IN MINUTES', c9 + 0.4), ('RADAR AND TAX RECORDS', 'ALREADY SITTING ON HARD DRIVES', c9 + 3.6),
                ('ROBOTIC FURNACE', 'FIFTY WILD GUESSES A MONTH', c10 + 1.4)]
        for i, (a, b, t) in enumerate(slow):
            x, y, r = -640, 110 + i * 140, (-2, 1.5)[i]
            s.mv(P.ticket(a, b, w=560, s=1.5, seed=10 + i), t, 0.26, (x - 30, y - 50, r + 6, 1.5), (x, y, r), ease=acc, snd='slap')
            s.stamp(t + 0.9, wait, x + 190, y - 14, -8 + i * 5, shake=5)
        for i, (a, b, t) in enumerate(fast):
            x, y, r = 640, 70 + i * 135, (2, -1.5, 1)[i]
            s.mv(P.ticket(a, b, w=560, s=1.5, seed=20 + i), t, 0.26, (x + 30, y - 50, r - 6, 1.5), (x, y, r), ease=acc, snd='slap')
            s.stamp(t + 0.8, go, x + 196, y - 14, -7 + i * 4, shake=5)
        for i in range(6):
            s.snd(c8 + 0.5 + i * 0.3, 'tick', vol=1.2)
        s.key(0, 0, -130, 0.96)
        s.key(c3, 0, -130, 0.98)
        s.key(c5, 0, -160, 1.0)
        s.key(c5 + 2.0, 0, -300, 0.96)
        s.key(c6, 0, -300, 0.97)
        s.key(c7, 0, -10, 0.82)
        s.key(s.dur, 0, -6, 0.85)

    def gauge_at(s, t):
        n = int(cl((t - s.c8 - 0.5) / 0.3 + 1, 0, 6))
        return ('%.2f' % (0.76 - 0.01 * n), n >= 6)

    def tod_at(s, t):
        return lerp(0.45, 0.6, seg(t, 0, s.dur))


# ---------------------------------------------------------------- S12 dominoes
CALLS = [
    ("10,000 INDIANA JONES' FROM THE COUCH", 'A laptop team spends under $10,000 on compute, drops one GPS pin in the Iraqi floodplain, and hits the palace walls of Agade on the first radar pass and test trench.',
     '45%', 'BY MID-2027', 'Linear A deciphered  /  Planet Nine  /  Satoshi unmasked'),
    ('XENOMATHEMATICS AND THE $50 BILLION WEEKEND HARD FORK', 'A machine-verified Lean 4 proof that P ≠ NP, built on a 30-million-line "alien invariant" that zero living mathematicians can explain.',
     '35%', 'BEFORE DECEMBER 2027', 'Twin Prime Conjecture  /  VP ≠ VNP  /  a ZK-hash broken classically'),
    ('SIXTY DAYS FROM BIOPSY TO SYRINGE', 'A symptomatic Fatal Familial Insomnia patient gets an AI-designed IV therapy. Prion seeding halts and deep sleep returns within 60 days.',
     '45%', 'BY MID-2028', 'Universal antivenom  /  fruit fly brain upload  /  45-day genetic rescues'),
    ('LK-99, EXCEPT EVERYBODY REPLICATES IT BY THURSDAY', 'An ambient-pressure superconductor levitates over hardware-store dry ice. MIT, Tokyo and ETH Zurich replicate it on livestream within 72 hours.',
     '30%', 'BY MID-2028', 'Iron-nitride supermagnet  /  fusion confinement doubled in software'),
    ('THREE GUYS IN AN APARTMENT VS. $300 BILLION OF NVIDIA', 'Three engineers with $15,000 of Aeon compute clean-room replace CUDA, cuDNN and NCCL in 60 days, wiping $300B+ off Nvidia\'s market cap in a week.',
     '55%', 'BEFORE THE END OF 2027', 'OpenSSH skeleton key  /  open CAD kernel  /  "Spectre-2027"'),
    ('THE CRON JOB THAT TANKED AN S&P 500 STOCK', 'An autonomous AI short-seller with zero human analysts exposes Enron-scale fraud inside a $50B+ S&P 500 company, erasing half its market cap before lunch.',
     '65%', 'BY DECEMBER 2027', 'Cold case unmasked for $500  /  zero-founder company at $10M revenue'),
]
BL = (0.5, 430.0, 0.5, 0.0, (0.17, 0.15, 0.10), 0.16)


class S12(Late):
    """The first cut of the predictions: six dominoes in 55 seconds. Superseded by the chain scenes in scenes_c.py
    and left out of film.py's scene list. Kept as the short version."""
    name, slug, fin = 's12', 'SIX DOMINO CHAINS', 0.5
    rect, tod, lamp_r = (-500, -700, 10300, 600), 0.72, (1400, 900)
    SP, H, Y0 = 1580, 8.3, -95

    def build(s):
        s.dom = [P.Domino(P.domino_face(i + 1, *CALLS[i]), i * s.SP, s.Y0) for i in range(6)]
        s.hold('intro', 1.6)
        s.tf = []
        for i in range(6):
            t = s.hold('d%d' % i, 0.5 + s.H)
            s.tf.append(t)
            s.snd(t + 0.5, 'clack', vol=1.4)
            s.shakes.append((t + 0.5, 12))
            s.at(t + 0.5, lambda pl, d=s.dom[i]: d.draw(pl.img, pl.M, 1.0))
        s.hold('end', 0.6)
        s.live.append(s.doms)
        for i in range(6):
            x = i * s.SP + 750
            s.key(s.tf[i] - (0.1 if i else 1.6), x, 0, 1.0)
            s.key(s.tf[i] + 0.5 + s.H - 1.2, x + 26, 0, 1.0)
        s.key(s.dur, 5 * s.SP + 790, 0, 1.0)

    def th(s, i, t):
        if t >= s.tf[i]:
            return ei(seg(t, s.tf[i], s.tf[i] + 0.5), 2.4)
        if i > 0 and t >= s.tf[i - 1] + 0.5:
            return 0.045 * eo(seg(t, s.tf[i - 1] + 0.5, s.tf[i - 1] + 0.62))
        return 0.0

    def doms(s, fr, C, t):
        cx = xf(np.linalg.inv(C), W / 2, H / 2)[0]
        for i, d in enumerate(s.dom):
            if abs(d.x - cx) > 2700 and abs(d.x + 1500 - cx) > 2700:
                continue
            th = s.th(i, t)
            if th < 1.0:
                d.draw(fr, C, th)

    def lamp_gain(s, t):
        return 0.5

    def camera(s, t):
        C = Desk.camera(s, t)
        s.lamp_at = (xf(np.linalg.inv(C), W / 2, H / 2)[0], -60)
        return C

    def blinds_at(s, t):
        return (BL[0], BL[1], BL[2], round(t * 5.0, 1), BL[4], BL[5])


MINIS = ['LINEAR A DECIPHERED', 'AGADE FOUND', 'LOST CITY MAPPED', 'PLANET NINE', 'SATOSHI UNMASKED', 'TWIN PRIMES', 'P ≠ NP', 'VP ≠ VNP',
         'ZK-HASH BROKEN', 'THEOREM WITHHELD', 'LEAN CERTIFICATE TRACK', 'ML-KEM SWAP', 'UNDERGRAD CHALK PROOFS', 'FRUIT FLY UPLOAD',
         'UNIVERSAL ANTIVENOM', 'FFI HALTED', '45-DAY GENE RESCUE', 'IRON-NITRIDE MAGNET', 'DRY-ICE SUPER- CONDUCTOR', 'FUSION CONFINEMENT 2X',
         'SUBFIELD WIPED OUT', 'HUBBLE TENSION BUG', 'OPENSSH SKELETON KEY', 'NO HUMAN CODE EDITS', 'CUDA REPLACED', 'OPEN CAD KERNEL',
         'SPECTRE- 2027', 'AI SHORT- SELLER', 'COLD CASE UNMASKED', '$100M ZERO-HUMAN HEIST', 'ZERO-FOUNDER $10M CO.', 'TIER 0 SPLIT',
         'FLAGSHIP SHELVED', 'FRONTIER ON A MACBOOK']


def mini_face(i, label, s=1.5):
    w, h = 330, 160
    im = P._round_mask(P._ivory(w, h, s, 200 + i), 16 * s)
    P.aa(im, lambda dd, q: dd.rounded_rectangle([2 * s * q, 2 * s * q, (w - 2) * s * q, (h - 2) * s * q], radius=15 * s * q, outline=(150, 140, 118, 255), width=int(2 * s * q)), 2)
    P.paste(im, text('%02d' % (i + 1), 'disp', 76, (22, 22, 26), s=s), 16 * s, 16 * s)
    P.paste(im, text(label, 'mono_b', 21, (56, 52, 46), maxw=190, lead=1.22, s=s), 120 * s, 26 * s)
    return from_pil(im, s, 0, h * s / 2)


class S12b(Late):
    name, slug, fin, fout = 's12b', 'APPENDIX: 34 PREDICTIONS', 0.0, 0.5
    rect, tod, lamp_r, blinds = (-1500, -900, 1500, 900), 0.76, (1500, 1000), BL

    def build(s):
        s.hold('all', 9.0)
        s.dm = []
        for i, lab in enumerate(MINIS):
            r, c = divmod(i, 6)
            d = P.Domino(mini_face(i, lab), -1040 + c * 352, -500 + r * 186, t=30)
            t = 1.0 + i * 0.105
            s.dm.append((d, t))
            s.snd(t + 0.3, 'clack', vol=0.55)
            s.at(t + 0.3, lambda pl, d=d: d.draw(pl.img, pl.M, 1.0))
        s.live.append(s.doms)
        s.key(0, 0, -45, 0.78)
        s.key(s.dur, 0, -45, 0.83)

    def doms(s, fr, C, t):
        for d, t0 in s.dm:
            th = ei(seg(t, t0, t0 + 0.3), 2.2)
            if th < 1.0:
                d.draw(fr, C, th)

    def lamp_gain(s, t):
        return 0.5


# ---------------------------------------------------------------- S13 tier 0
class S13(Late):
    name, slug, fin, fout = 's13', 'TIER 0', 0.5, 0.5
    tod, rect = 0.8, (-1400, -800, 1400, 800)

    def build(s):
        im, d = P.sheet(560, 400, 1.5, seed=81, tint=(212, 182, 120))
        P.paste(im, text('FLAGSHIP WEIGHTS', 'type', 44, (40, 30, 20), s=1.5), 40 * 1.5, 36 * 1.5)
        P.paste(im, text('UNCAPPED  /  0.68', 'mono_b', 26, (90, 66, 40), s=1.5, track=1), 42 * 1.5, 104 * 1.5)
        d.rectangle([40 * 1.5, 150 * 1.5, 520 * 1.5, 152 * 1.5], fill=(120, 90, 50, 255))
        folder = with_shadow(from_pil(im, 1.5), 14, 0.5)
        lap = P.laptop(1.3)
        c1 = s.cap('c1', "You might never touch the real model because you're a pleb.")
        c2 = s.cap('c2', 'By 2028, a major lab will shelve a planned flagship release')
        c2b = s.cap('c2b', "because the model's first consequential achievement was making itself obsolete before launch day. 55%.")
        c3 = s.cap('c3', 'And there is a real chance, call it 30%, that 2027 is the year you never use the flagship weights again.')
        c4 = s.cap('c4', 'That creates a wild barbell.')
        c5 = s.cap('c5', 'At the exact moment the uncapped 0.68 "Tier 0" frontier disappears behind lab badges,')
        c6 = s.cap('c6', "those same algorithmic efficiency gains will crush late-2026 frontier intelligence")
        c6b = s.cap('c6b', 'down into an uncensorable offline file running on a 32GB MacBook in airplane mode by the end of 2028. 60%.')
        s.hold('end', 1.4)
        FX, FY = -640, -150
        s.mv(folder, 0.5, 0.7, (-1700, -100, -12), (FX, FY, -3), snd='slide')
        s.stamp(c1 + 2.0, P.stamp_mark('TIER 0', P.RED, 62, check=False, s=1.5, seed=7, sub='LAB BADGES ONLY'), FX + 40, FY + 80, -8, shake=9)
        s.mv(P.ticket('FLAGSHIP RELEASE', 'LAUNCH DAY', w=520, s=1.5, seed=31), c2 + 0.4, 0.26, (FX - 20, 150, 8, 1.5), (FX, 200, 2), ease=acc, snd='slap')
        s.stamp(c2 + 2.0, P.stamp_mark('SHELVED', P.RED, 36, check=False, s=1.5, seed=9), FX + 150, 190, -7, shake=6)
        s.write(c2b + 4.4, 0.5, HandText('55%', 'marker', 84, P.RED), FX + 280, 120, -6, tool='marker')
        s.write(c3 + 1.6, 0.5, HandText('30%', 'marker', 84, P.RED), FX + 300, FY - 150, -5, tool='marker')
        LX, LY = 600, -110
        s.mv(lap, c4 + 0.3, 0.8, (1900, 0, 14, 0.82), (LX, LY, 3, 0.82), snd='slide')
        s.mv(P.sticky('airplane mode.\n32GB.', 1.5, 250, 170, size=44), c6b + 2.2, 0.26, (LX + 190, LY - 250, 16, 1.5), (LX + 150, LY - 170, 7), ease=acc, snd='slap')
        s.stroke(c4 + 1.3, 1.9, Stroke([p_ellipse(FX, FY + 110, 400, 400, amp=7, seed=1), p_line(FX + 390, FY + 60, LX - 380, LY + 10, amp=6, seed=2),
                                        p_ellipse(LX, LY, 390, 290, amp=7, seed=3, start=3.0)], P.RED, 11), tool='marker')
        s.write(c6b + 3.4, 0.5, HandText('60%', 'marker', 84, P.RED), LX + 150, LY + 200, -5, tool='marker')
        s.key(0, 0, -10, 0.80)
        s.key(s.dur, 0, -10, 0.86)

    def lamp_gain(s, t):
        return 0.6


# ---------------------------------------------------------------- S14 premise
class S14(Late):
    name, slug, fin, fout = 's14', 'THE PREMISE', 0.5, 0.5
    tod = 0.86

    def build(s):
        docs = [P.doc('src', 1.4, 0), P.doc('proof', 1.4, 1), P.doc('file', 1.4, 2)]
        O = [(-800, -450, -2), (-240, -462, 1.2), (320, -448, -1.2)]
        for dc, o in zip(docs, O):
            s.bake(-1, dc, *o)
        c1 = s.cap('c1', 'Every modern institution we have, software engineering, patent law, academic peer review, financial auditing, clinical medicine,')
        c1b = s.cap('c1b', 'was built on the unstated premise that human understanding comes before human action.')
        c2 = s.cap('c2', 'Somebody in the building had to understand the source code before shipping the binary;')
        c3 = s.cap('c3', 'somebody on the referee panel had to follow every lemma before blessing the theorem;')
        c4 = s.cap('c4', 'somebody on the audit committee had to read the subsidiary filings.')
        c5 = s.cap('c5', "Wherever a fast verifier exists, competitive markets are about to skip Maynard's pen-and-paper pause.", lead=0.4)
        s.hold('end', 1.6)
        for j, (c, n) in enumerate(((c2, 6), (c3, 6), (c4, 5))):
            o = O[j]
            for i in range(n):
                y = docs[j].ys[i] + 9
                p0, p1 = loc(*o, 62, y), loc(*o, 400 - (i * 37) % 90, y)
                s.stroke(c + 0.2 + i * 0.78, 0.62, Stroke([p_line(*p0, *p1, amp=1.6, seed=j * 9 + i)], PENC, 3.2), tool='pencil', vol=0.6)
        vm = P.stamp_mark('VERIFIED', P.GREEN, 58, s=1.5, seed=11)
        for j, o in enumerate(O):
            x, y = loc(*o, 235, 400)
            s.stamp(c5 + 2.6 + j * 0.42, vm, x, y, (-9, -5, -11)[j], shake=9, sc=0.9)
        s.key(0, 0, -100, 0.93)
        s.key(c2, -20, -110, 0.97)
        s.key(c5, 20, -110, 1.0)
        s.key(s.dur, 20, -105, 1.03)

    def lamp_gain(s, t):
        return 0.5


# ---------------------------------------------------------------- S15 coda
def coda_page(s, O, blue=1.0):
    """the alien proof again, with Dana's pencil, and (optionally) the sophomore's pen. returns pen items."""
    pg, A = P.ugc_page(1.5)
    s.bake(-1, pg, *O)
    L = lambda lx, ly: loc(O[0], O[1], O[2], lx, ly)
    fx, fy = L(450, 782)
    s.at(-1, lambda pl: Stroke([p_ellipse(fx, fy, 205, 172, amp=5, seed=9)], PENC, 4.5).draw(pl.img, pl.M, 1.0))
    sx, sy = L(1090, 700)
    s.bake(-1, P.sticky('alien\ncraziness', 1.5, 300, 200, size=62), sx, sy, O[2] - 4)
    pen = []
    rng = np.random.default_rng(4)
    for i in range(4):
        a = -2.4 + i * 1.25
        p0 = np.array([fx + math.cos(a) * 150, fy + math.sin(a) * 150])
        p1 = np.array([fx + math.cos(a) * 330, fy + math.sin(a) * 300])
        tt = np.linspace(0, 1, 70)[:, None]
        n = np.array([-(p1 - p0)[1], (p1 - p0)[0]]) / np.linalg.norm(p1 - p0)
        pts = p0 + (p1 - p0) * tt + n * (13 * np.sin(tt * 9 * math.pi))
        pen.append(Stroke([pts], INKB, 3.4))
    q0, q1 = L(120, 960), L(330, 880)
    pen.append(Stroke([p_line(*q0, *q1, n=20, amp=0), p_line(q1[0] - 30, q1[1] - 4, q1[0], q1[1], n=6, amp=0), p_line(q1[0] - 14, q1[1] + 26, q1[0], q1[1], n=6, amp=0)], INKB, 3.4))
    txt = (HandText('obvious.', 'hand_b', 78, INKB), L(40, 850), O[2] - 4)
    return pen, txt


class S15(Late):
    name, slug, fin = 's15', 'THE SPLIT', 0.5
    rect, lamp_r = (-1300, -800, 4200, 800), (1600, 1000)
    PGO = (2720, -640, 2)

    def tod_at(s, t):
        return lerp(0.88, 1.0, seg(t, 0, s.dur))

    def lamp_gain(s, t):
        return 0.4

    def build(s):
        s.plank = P.plank(1900, 330, 1.0)
        s.bake(-1, s.plank, -980, -200, -1)
        s.kan = P.kanna(1.2)
        im, _ = P.lined_pad(620, 800, 1.0, seed=8)
        PO = (1180, -560, -3)
        s.bake(-1, with_shadow(from_pil(im, 1.0, 0, 0), 12, 0.5), *PO)
        Lp = lambda lx, ly: loc(PO[0], PO[1], PO[2], lx, ly)
        pen, txt = coda_page(s, s.PGO)
        c1 = s.cap('c1', "Human understanding won't vanish, though; it will split by age,")
        c2 = s.cap('c2', 'much like hand-forging wood planes in Kyoto survived power planers')
        c3 = s.cap('c3', 'because the slow struggle trained a kind of material judgment nothing else could.')
        c4 = s.cap('c4', 'Maynard explained why he still tells AI to stop talking so he can go struggle alone with pen and paper:')
        c5 = s.cap('c5', '*"Only when I ran into brick walls and failed to prove things did I appreciate the problem*')
        c6 = s.cap('c6', '*and appreciate why you make some choices and not other choices."*')
        c7 = s.cap('c7', 'Senior researchers find machine gadgets alien because they spent thirty years hitting human brick walls.')
        c8 = s.cap('c8', 'Nineteen-year-old college sophomores have zero sunk priors.')
        c9 = s.cap('c9', 'Just like post-war physics students picked up Feynman diagrams as native common sense while the old guard fought them,')
        c10 = s.cap('c10', 'by 2029 undergrads will do the same thing, just "Aeon-native".')
        s.hold('end', 1.6)
        s.tp0, s.tp1 = c1 + 1.2, c3 + 3.6
        s.snd(s.tp0, 'plane', dur=s.tp1 - s.tp0)
        s.live.append(s.planing)
        # brick walls on the pad
        wx = 440
        for i in range(4):
            y = 150 + i * 120
            if i < 3:
                bw = [p_poly([Lp(wx, y - 44), Lp(wx + 70, y - 44), Lp(wx + 70, y + 30), Lp(wx, y + 30), Lp(wx, y - 44)], 8, 1.2, i),
                      p_line(*Lp(wx, y - 19), *Lp(wx + 70, y - 19), n=8, amp=1), p_line(*Lp(wx, y + 6), *Lp(wx + 70, y + 6), n=8, amp=1),
                      p_line(*Lp(wx + 35, y - 44), *Lp(wx + 35, y - 19), n=4, amp=0), p_line(*Lp(wx + 22, y - 19), *Lp(wx + 22, y + 6), n=4, amp=0),
                      p_line(*Lp(wx + 46, y + 6), *Lp(wx + 46, y + 30), n=4, amp=0)]
                s.at(-1, lambda pl, bw=bw: Stroke(bw, PENC, 3).draw(pl.img, pl.M, 1.0))
                t0 = c4 + 2.6 + i * 2.5
                pts = np.array([Lp(96 + u * (wx - 100), y + 8 * math.sin(u * 14 + i)) for u in np.linspace(0, 1, 60)])
                s.stroke(t0, 1.3, Stroke([pts], PENC, 3.4), tool='pencil', vol=0.7)
                s.snd(t0 + 1.3, 'tick', vol=1.5)
                s.stroke(t0 + 1.6, 0.3, Stroke([p_line(*Lp(100, y + 22), *Lp(wx - 20, y - 22), amp=3, seed=i)], PENC, 4), tool='pencil', vol=0.9)
            else:
                t0 = c6 + 1.2
                pts = np.array([Lp(96 + u * 470, y - (70 * math.exp(-((u - 0.5) / 0.2) ** 2)) * 0 + 6 * math.sin(u * 12)) for u in np.linspace(0, 1, 70)])
                s.stroke(t0, 1.5, Stroke([pts], PENC, 3.6), tool='pencil', vol=0.7)
                cx, cy = Lp(575, y - 30)
                s.stroke(t0 + 1.7, 0.4, Stroke([np.array([[cx, cy + 22], [cx + 16, cy + 42], [cx + 52, cy - 8]], float)], PENC, 5), tool='pencil')
        for i, sk in enumerate(pen):
            s.stroke(c8 + 1.6 + i * 0.95, 0.75, sk, tool='pen', vol=0.6)
        s.write(c10 + 1.0, 0.9, txt[0], txt[1][0], txt[1][1], txt[2], tool='pen')
        fx, fy = loc(*s.PGO, 450, 782)
        s.key(0, -80, -110, 0.9)
        s.key(c4 - 0.6, -40, -110, 0.94)
        s.key(c4 + 1.0, 1500, -150, 1.02)
        s.key(c7 - 0.3, 1510, -140, 1.05)
        s.key(c7 + 1.2, fx + 120, fy + 60, 0.98)
        s.key(s.dur, fx + 110, fy + 64, 1.04)

    def planing(s, fr, C, t):
        e = eio(seg(t, s.tp0, s.tp1))
        x0, x1 = -820.0, 640.0
        x = lerp(x0, x1, e)
        M = C @ T(-980, -200) @ R(-1)
        if e > 0:
            blit(fr, s.light_strip, M @ T(x0 + 980 + 60, -62) @ S((x - x0) / 8.0, 124 / 8.0), 0.5)
            n = int(10 + 120 * e)
            th = np.linspace(0, 1.5 * math.pi + 9 * e, n)
            r = 16 + 5.2 * th
            cx, cy = x + 90 + 980, -150 - 40 * e
            pts = np.stack([cx + np.cos(th + 1.2) * r, cy - np.sin(th + 1.2) * r * 0.9], 1)
            pts = np.array([xf(T(-980, -200) @ R(-1), px, py) for px, py in pts])
            Stroke([pts], (238, 216, 170), 20, 0.92).draw(fr, C, 1.0)
            Stroke([pts + 3], (196, 160, 110), 3).draw(fr, C, 1.0)
        kx, ky = xf(T(-980, -200) @ R(-1), x + 980, 0)
        place(fr, C, s.kan, kx, ky, -1)

    light_strip = np.full((8, 8, 4), (255, 244, 214, 255), np.uint8)


class S16(Late):
    name, slug, fin = 's16', '', 0.0
    rect, tod, lamp_r = (1300, -900, 4900, 900), 1.0, (1600, 1000)
    PGO = S15.PGO

    def build(s):
        pen, txt = coda_page(s, s.PGO)
        s.at(-1, lambda pl: [sk.draw(pl.img, pl.M, 1.0) for sk in pen] and None)
        s.at(-1, lambda pl: txt[0].draw(pl.img, pl.M, txt[1][0], txt[1][1], 1.0, txt[2]))
        fx, fy = loc(*s.PGO, 450, 782)
        c1 = s.cap('c1', 'Bookmark this one for next Christmas.', lead=0.8)
        s.hold('sig', 2.6)
        s.t_off = s.hold('title', 7.5)
        s.hold('tail', 3.0)
        rb = P.ribbon(1.2)
        bx, by = loc(*s.PGO, 700, -40)
        s.mv(rb, c1 + 0.5, 0.5, (bx + 60, by - 140, 16, 1.5), (bx, by, 4), ease=acc, snd='slap')
        x, y = loc(*s.PGO, 560, 1080)
        s.write(s.cue['sig'] + 0.2, 0.8, HandText('-Dave', 'marker', 92, P.RED), x, y, -6, tool='marker')
        s.snd(s.t_off + 0.6, 'lamp')
        s.snd(s.t_off + 4.6, 'tick', vol=1.3)
        s.snd(s.t_off + 5.6, 'tick', vol=1.3)
        s.snd(s.t_off + 7.6, 'write', dur=2.2, kind='pencil', vol=0.9)
        s.T1 = text('WHAT TO EXPECT FROM AEON', 'disp', 132, (246, 241, 230), anchor='cc', track=2)
        s.T2 = text("DAVE GOLDBLATT   /   DAVE'S QUICK HITS", 'mono_b', 32, (246, 241, 230), anchor='cc', track=3)
        s.T3 = text('davesquickhits.substack.com', 'mono', 28, (200, 196, 186), anchor='cc', track=1)
        s.T4 = text("Made entirely in code. The captions are the essay's own sentences, trimmed to fit.", 'serif_ri', 30, (200, 196, 186), anchor='cc')
        s.key(0, fx + 110, fy + 64, 1.04)
        s.key(c1 + 0.4, fx + 110, fy + 64, 1.04)
        s.key(s.t_off, fx + 60, fy - 150, 0.74)
        s.key(s.dur, fx + 60, fy - 150, 0.70)

    def lamp_gain(s, t):
        return 0.4 if t < s.t_off + 0.6 else 0.0

    def light(s, t):
        L = Desk.light(s, t)
        k = seg(t, s.t_off + 0.6, s.t_off + 1.6)
        L['gain'] = round(lerp(1.0, 0.30, k) * (1 - seg(t, s.dur - 1.2, s.dur - 0.2)), 3)
        return L

    def over(s, fr, t):
        a = min(seg(t, s.t_off + 1.2, s.t_off + 2.0), 1 - seg(t, s.dur - 1.6, s.dur - 0.8))
        if a > 0:
            place(fr, IDENT, s.T1, W / 2, 440, op=a, sh=False)
            place(fr, IDENT, s.T2, W / 2, 566, op=a * seg(t, s.t_off + 1.6, s.t_off + 2.3), sh=False)
            place(fr, IDENT, s.T3, W / 2, 622, op=a * seg(t, s.t_off + 1.9, s.t_off + 2.6), sh=False)
            place(fr, IDENT, s.T4, W / 2, 960, op=a * seg(t, s.t_off + 2.6, s.t_off + 3.4) * 0.9, sh=False)

    def hud(s, fr, t):
        if t < s.dur - 0.8:
            Scene.hud(s, fr, t)

    def gauge_at(s, t):
        return ('0.68', True) if t >= s.t_off + 5.6 else ('0.69', True) if t >= s.t_off + 4.6 else ('0.70', True)


SCENES_B = [S09, S10, S12, S12b, S13, S14, S15, S16]
