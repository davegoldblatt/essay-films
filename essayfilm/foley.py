"""Foley: the film's sound effects, built from the same event log the picture was drawn from.

Every scene logs what happens on screen with snd(t, name, ...). This module turns that log into one stereo track.
Impacts are recorded CC0 samples (Kenney packs in samples/, see samples/LICENSE.txt). Only long friction sounds
(writing, sliding, the printer, the phone buzz) are synthesized, and those are kept dark. Everything sits in one
small synthetic room over a quiet room tone.

The vocabulary, i.e. the names snd() understands:

    paper     a sheet landing                      (Desk.mv logs this for you)
    slide     something pushed across the desk     kw: dur
    slap      a card or sticker slapped down
    stamp     rubber stamp onto paper              (Desk.stamp logs this)
    write     pencil, pen, marker or crayon        kw: dur, kind, cont   (Desk.write and Desk.stroke log this)
    clack     a hard tile falling flat on wood     vol > 1 is a big one
    tick      a small wooden tock
    lamp      one plastic switch
    buzz      a phone rattling on wood
    printer   pins and carriage in a box           kw: dur
    plane     a hand plane taking a shaving        kw: dur
    whoosh    air, for a fast move                 kw: dur
    scan      a scanner pass (currently silent)

Every name takes vol (default 1.0). A name that is not in this list makes no sound; build() says so.
To add a sound, add a branch to sampled() (recorded) or _one() (synthesized) and a line here.

History: versions 1 and 2 were fully synthesized and both sounded harsh to a listener. Measuring recorded foley
showed why: real impacts carry almost nothing above 1 to 2 kHz. See docs/GOTCHAS.md."""
import os, json, zlib, wave
import numpy as np
from scipy.signal import fftconvolve, oaconvolve, butter, sosfilt

SR = 48000
FPS = 30
SAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'samples') + '/'
KNOWN = ('paper', 'slide', 'slap', 'stamp', 'write', 'clack', 'tick', 'lamp', 'buzz', 'printer', 'plane', 'whoosh', 'scan')


def rng_for(*k):
    return np.random.default_rng(zlib.crc32(repr(k).encode()))


def norm(x, peak):
    m = np.abs(x).max()
    return x * (peak / m) if m > 0 else x


def en(x):
    """scale to unit energy, so mix weights are energy ratios and a long low thump cannot bury a short bright click"""
    return x / (np.sqrt(np.sum(x * x)) + 1e-12)


_HP = butter(2, 60, btype='high', fs=SR, output='sos')


def hp(x):
    """nothing below 60 Hz: real objects barely radiate it and small speakers cannot play it"""
    return sosfilt(_HP, x)


def env(n, a, d):
    """attack a seconds, then exponential decay with time constant d seconds"""
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-5)) * np.exp(-np.maximum(0, t - a) / d)


def tnoise(r, n, slope, lo, hi):
    """noise with a power slope in dB/octave (0 white, -3 pink) and soft 18 dB/oct skirts at lo and hi"""
    n2 = int(2 ** np.ceil(np.log2(max(n, 64))))
    X = np.fft.rfft(r.normal(0, 1, n2))
    f = np.fft.rfftfreq(n2, 1.0 / SR)
    f[0] = 1e-3
    g = (f / 1000.0) ** (slope / 6.02) / np.sqrt(1 + (lo / f) ** 6) / np.sqrt(1 + (f / hi) ** 6)
    return np.fft.irfft(X * g, n2)[:n]


class Modes:
    """a resonant object: frequencies, decay time constants, gains"""

    def __init__(self, seed, n, flo, fhi, tau0, f0, p=0.5, gtilt=0.3):
        r = rng_for('modes', seed)
        self.f = np.sort(np.exp(r.uniform(np.log(flo), np.log(fhi), n)))
        self.tau = tau0 * (f0 / self.f) ** p
        self.g = (f0 / self.f) ** gtilt * r.uniform(0.45, 1.0, n)

    def ir(self, r, dur, spread=0.35, detune=0.004, pitch=1.0):
        t = np.arange(int(dur * SR)) / SR
        h = np.zeros(len(t))
        for f, tau, g in zip(self.f, self.tau, self.g):
            f2 = f * pitch * (1 + r.normal(0, detune))
            h += g * (1 + r.uniform(-spread, spread)) * np.exp(-t / tau) * np.sin(2 * np.pi * f2 * t + r.uniform(0, 0.6))
        return h


def strike(h, contact_ms):
    """a contact of finite length: a raised-cosine force pulse. Long contacts are soft and dull."""
    k = max(2, int(contact_ms * 1e-3 * SR))
    return np.convolve(h, np.sin(np.pi * (np.arange(k) + 0.5) / k) ** 2)[:len(h)]


DESK = Modes(11, 20, 70, 950, 0.021, 120, 0.5, 0.35)      # thick wooden top: low, quickly damped
HANDLE = Modes(12, 7, 650, 2100, 0.0035, 900, 0.6)          # the stamp's wooden handle
DOMINO = Modes(13, 14, 1700, 9500, 0.0058, 2200, 0.7, 0.5)  # a small stiff block
SWITCH = Modes(14, 9, 1100, 5200, 0.0022, 1800, 0.6, 0.4)   # a plastic rocker
TOCK = Modes(15, 13, 280, 2600, 0.013, 500, 0.5, 0.0)       # a small wooden click, clockwork-like
BOX = Modes(16, 12, 280, 2700, 0.004, 600, 0.5, 0.3)        # a plastic housing (printer, scanner)


def train(r, n, rate, jitter, amp=None):
    """impulses at a (possibly time-varying) rate with timing jitter"""
    out = np.zeros(n)
    t = 0.0
    while True:
        i = int(t * SR)
        if i >= n:
            break
        rt = rate(t) if callable(rate) else rate
        if rt > 1:
            out[i] += (amp(t) if amp else 1.0) * r.uniform(0.6, 1.0)
            t += (1.0 / rt) * (1 + r.normal(0, jitter))
        else:
            t += 0.01
    return out


def velocity(r, dur, n, cont, slow=1.0):
    """speed of the tip over time, 0..1. Handwriting is a run of short bell-shaped strokes with lifts between words."""
    t = np.arange(n) / SR
    edge = np.clip(t / 0.05, 0, 1) * np.clip((dur - t) / 0.07, 0, 1)
    if cont or dur < 0.75:
        k = int(dur * 3.2) + 3
        v = 0.62 + 0.38 * np.interp(t, np.linspace(0, dur + 0.2, k), r.random(k))
        return v * edge, []
    v, downs, x, word = np.zeros(n), [], 0.03, int(r.integers(4, 8))
    while x < dur - 0.05:
        d = r.uniform(0.09, 0.21) * slow
        a, b = int(x * SR), min(n, int((x + d) * SR))
        if b - a > 8:
            v[a:b] = np.maximum(v[a:b], r.uniform(0.55, 1.0) * np.sin(np.pi * np.linspace(0, 1, b - a)) ** 1.3)
        downs.append(x)
        x += d + r.uniform(0.008, 0.04)
        word -= 1
        if word <= 0:
            x += r.uniform(0.10, 0.2)
            word = int(r.integers(4, 8))
    return v * edge, downs


FRICTION = {  # slope dB/oct, low edge, bright top, grain-flutter depth, flutter rate, peak, body share
    'pencil': (-3.0, 500, 2600, 0.22, 46, 0.016, 0.35),
    'marker': (-4.0, 240, 1700, 0.10, 30, 0.016, 0.40),
    'crayon': (-3.5, 300, 2000, 0.42, 34, 0.020, 0.40),
    'pen': (-3.0, 700, 3000, 0.15, 60, 0.010, 0.25),
}


def friction(r, n, v, slope, lo, top, depth, frate, body):
    dull, bright = tnoise(r, n, slope - 1.5, lo, top * 0.5), tnoise(r, n, slope, lo, top)
    dull, bright = dull / (dull.std() + 1e-9), bright / (bright.std() + 1e-9)
    k = int(n / SR * frate) + 3
    fl = 1 - depth + depth * np.interp(np.arange(n) / SR, np.arange(k) / float(frate), r.random(k))
    x = (dull * (1 - v) * 0.8 + bright * v) * v ** 1.2 * fl
    rum = tnoise(r, n, -6, 80, 480)
    return x + body * rum / (rum.std() + 1e-9) * v ** 1.5


_bank = {}


def bank(cat):
    """all recorded takes of one kind, trimmed of leading silence"""
    if cat not in _bank:
        import re
        out = []
        for f in sorted(os.listdir(SAMPLES)):
            if re.sub(r'[_0-9]*\.wav$', '', f) == cat:
                w = wave.open(SAMPLES + f, 'rb')
                a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
                nz = np.where(np.abs(a) > np.abs(a).max() * 0.01)[0]
                out.append(a[max(0, nz[0] - 48):])
        _bank[cat] = out
    return _bank[cat]


def take(r, cat, pitch=0.06, cut=None):
    """a random take, with a little pitch variation so repeats never match, optionally darkened"""
    b = bank(cat)
    a = b[int(r.integers(len(b)))]
    k = 1 + r.uniform(-pitch, pitch)
    a = np.interp(np.arange(0, len(a) - 1, k), np.arange(len(a)), a)
    if cut:
        a = sosfilt(butter(2, cut, btype='low', fs=SR, output='sos'), a)
    return a / (np.abs(a).max() + 1e-9)


def lay(parts):
    n = max(len(p) for p, _ in parts)
    x = np.zeros(n)
    for p, g in parts:
        x[:len(p)] += p * g
    return x


def sampled(name, kw, r):
    vol = kw.get('vol', 1.0)
    if name == 'stamp':
        return norm(lay([(take(r, 'impact_soft_medium'), 1.0), (take(r, 'book_place', cut=2500), 0.45)]), 0.14) * vol
    if name == 'clack':
        if vol > 1.0:
            return norm(lay([(take(r, 'impact_wood_medium'), 1.0), (take(r, 'impact_plank_medium'), 0.7)]), 0.12)
        return norm(take(r, 'impact_wood_light', 0.12), 0.07) * min(1.0, vol * 1.6)
    if name == 'slap':
        return norm(take(r, 'book_place' if r.random() < 0.6 else 'impact_generic_light', cut=3500), 0.08) * vol
    if name == 'paper':
        return norm(lay([(take(r, 'footstep_carpet', 0.15), 1.0), (take(r, 'cloth', 0.15, cut=2500), 0.5)]), 0.035) * vol
    if name == 'slide':
        a = take(r, 'cloth', 0.1, cut=2200)
        return norm(lay([(a, 1.0), (np.concatenate([np.zeros(int(0.22 * SR)), take(r, 'cloth', 0.1, cut=2200)]), 0.7)]), 0.03) * vol
    if name == 'lamp':
        return norm(take(r, 'switch', 0.03), 0.09) * vol
    if name == 'tick':
        return norm(take(r, 'drop', 0.05, cut=3000), 0.055) * min(vol, 1.3)
    if name == 'scan':
        return np.zeros(8)
    return None


def one(name, kw, key):
    x = sampled(name, kw, rng_for(name, key))
    return hp(x if x is not None else _one(name, kw, key))


def _one(name, kw, key):
    r = rng_for(name, key)
    vol = kw.get('vol', 1.0)
    if name == 'stamp':        # rubber onto paper on a desk: soft and low, with a little handle knock
        n = int(0.3 * SR)
        x = en(strike(DESK.ir(r, 0.3), 4.0)) + 0.85 * en(tnoise(r, n, -4, 150, 1800) * env(n, 0.0015, 0.009)) \
            + 0.35 * en(strike(HANDLE.ir(r, 0.3), 0.8))
        return norm(x, 0.17) * vol
    if name == 'clack':        # a hard tile falling flat on wood
        n = int(0.22 * SR)
        big = vol > 1.0
        x = en(strike(DOMINO.ir(r, 0.22, pitch=0.62 if big else 0.85), 0.6 if big else 0.3)) \
            + (0.9 if big else 0.45) * en(strike(DESK.ir(r, 0.22, pitch=1.3), 1.6 if big else 1.0)) \
            + 0.5 * en(tnoise(r, n, -3, 700, 8000) * env(n, 0.0002, 0.003))
        return norm(x, 0.11) * min(vol, 1.25)
    if name == 'slap':         # card or sticker slapped down
        n = int(0.16 * SR)
        x = en(tnoise(r, n, -3, 280, 6500) * env(n, 0.0004, 0.0055)) + 0.45 * en(strike(DESK.ir(r, 0.16, pitch=1.3), 2.4))
        return norm(x, 0.085) * vol
    if name == 'paper':        # a sheet landing: soft, with a second flutter
        n = int(0.2 * SR)
        b = tnoise(r, n, -4.5, 220, 4200)
        d = int(r.uniform(0.028, 0.05) * SR)
        e2 = np.zeros(n)
        e2[d:] = env(n - d, 0.003, 0.012) * r.uniform(0.25, 0.5)
        x = en(b * (env(n, 0.004, 0.02) + e2)) + 0.3 * en(strike(DESK.ir(r, 0.2, pitch=1.3), 4.0))
        return norm(x, 0.05) * vol
    if name == 'lamp':         # one plastic switch
        n = int(0.1 * SR)
        x = en(strike(SWITCH.ir(r, 0.1), 0.25)) + 0.35 * en(strike(DESK.ir(r, 0.1, pitch=2.2), 1.0))
        return norm(x, 0.10) * vol
    if name == 'tick':         # a small wooden tock, never a beep
        n = int(0.16 * SR)
        x = en(strike(TOCK.ir(r, 0.16, pitch=r.uniform(0.96, 1.04)), 0.5)) + 0.35 * en(tnoise(r, n, -3, 1200, 5000) * env(n, 0.0002, 0.0012))
        return norm(x, 0.07) * min(vol, 1.3)
    if name == 'buzz':         # a phone rattling on wood: the desk being tapped ~172 times a second, twice
        n = int(0.95 * SR)
        t = np.arange(n) / SR
        gate = np.clip(np.minimum(t / 0.03, (0.36 - t) / 0.04), 0, 1) + np.clip(np.minimum((t - 0.5) / 0.03, (0.88 - t) / 0.04), 0, 1)
        tr = train(r, n, 172, 0.05) * gate
        x = en(fftconvolve(tr, strike(DESK.ir(r, 0.06, pitch=1.7), 1.4))[:n]) + 0.45 * en(fftconvolve(tr, tnoise(r, 480, -3, 1200, 4500) * env(480, 0.0002, 0.0015))[:n])
        return norm(sosfilt(butter(2, 1200, btype='low', fs=SR, output='sos'), x), 0.04) * vol
    dur = kw.get('dur', 1.0)
    n = int((dur + 0.15) * SR)
    t = np.arange(n) / SR
    edge = np.clip(t / 0.05, 0, 1) * np.clip((dur + 0.1 - t) / 0.1, 0, 1)
    if name == 'write':
        kind = kw.get('kind', 'pencil')
        slope, lo, top, depth, frate, pk, body = FRICTION[kind]
        v, downs = velocity(r, dur, n, kw.get('cont', 0), 1.35 if kind in ('crayon', 'marker') else 1.0)
        x = norm(friction(r, n, v, slope, lo, top, depth, frate, body), 1.0)
        tap = strike(DESK.ir(r, 0.08, pitch=1.4), 2.0)
        tap = tap / (np.abs(tap).max() + 1e-9)
        for d in downs:                                   # the tip touching down
            a = int(d * SR)
            b = min(n, a + len(tap))
            x[a:b] += 0.12 * r.uniform(0.4, 1.0) * tap[:b - a]
        return norm(x, pk) * vol
    if name == 'slide':
        v = np.sin(np.pi * np.clip(t / max(dur, 0.7), 0, 1)) ** 1.4 if 'dur' in kw else np.sin(np.pi * np.clip(t / 0.7, 0, 1)) ** 1.4
        return norm(friction(r, n, v, -3.0, 200, 3400, 0.12, 25, 0.6), 0.04) * vol
    if name == 'whoosh':
        v = np.sin(np.pi * np.clip(t / max(dur, 0.05), 0, 1)) ** 1.2
        return norm(friction(r, n, v, -5.0, 150, 1800, 0.0, 10, 0.3), 0.035) * vol
    if name == 'plane':
        k = int(dur * 2) + 3
        v = (0.7 + 0.3 * np.interp(t, np.linspace(0, dur + 0.2, k), r.random(k))) * np.clip(t / 0.5, 0, 1) * np.clip((dur - t) / 0.8, 0, 1)
        return norm(friction(r, n, v, -3.5, 350, 2200, 0.12, 18, 0.5), 0.020) * vol
    if name == 'printer':      # pins and a carriage in a plastic box, plus paper feed
        ramp = np.clip(t / 1.5, 0, 1) * np.clip((dur - t) / 1.2, 0, 1)
        tr = train(r, n, lambda tt: 26 + 58 * min(1, tt / 1.5) * max(0, min(1, (dur - tt) / 1.2)), 0.10)
        x = norm(fftconvolve(tr, strike(BOX.ir(r, 0.05), 0.5))[:n], 1.0) * ramp + 0.5 * norm(tnoise(r, n, -4, 260, 4800), 1.0) * ramp
        return norm(sosfilt(butter(2, 1800, btype='low', fs=SR, output='sos'), x), 0.022) * vol
    if name == 'scan':         # a quiet motor whir, no tone
        k = int(dur * 2) + 3
        am = 0.7 + 0.3 * np.interp(t, np.linspace(0, dur + 0.2, k), r.random(k))
        x = norm(tnoise(r, n, -6, 140, 900), 1.0) * am + 0.35 * norm(fftconvolve(train(r, n, 96, 0.05), strike(BOX.ir(r, 0.04, pitch=1.3), 0.6))[:n], 1.0)
        return norm(x * edge, 0.016) * vol
    return np.zeros(8)


def room_ir(seed, rt60=0.26, dur=0.4):
    """a small furnished room: a few early reflections, then decaying noise whose highs die first"""
    r = rng_for('room_ir', seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    lowp, highp = tnoise(r, n, -3, 150, 1800), tnoise(r, n, -3, 1800, 7000)
    tail = lowp / lowp.std() * np.exp(-t * 6.91 / rt60) + 0.6 * highp / highp.std() * np.exp(-t * 6.91 / (rt60 * 0.55))
    tail *= np.clip((t - 0.008) / 0.01, 0, 1)
    h = tail * 0.05
    for d, g in zip(r.uniform(0.004, 0.024, 5), r.uniform(0.25, 0.55, 5)):
        h[int(d * SR)] += g * 0.5 * r.choice([-1, 1])
    return h


def build(out):
    """event logs in `out` (order.json + one <scene>.json each) -> out/foley_bus.wav"""
    order = json.load(open(out + 'order.json'))
    off, total, evs = [], 0.0, []
    for nm in order:
        j = json.load(open(out + nm + '.json'))
        off.append(total)
        for (t, name, kw) in j['sfx']:
            evs.append((total + t, name, kw))
        total += j['frames'] / float(FPS)
    unknown = sorted({name for (_, name, _) in evs if name not in KNOWN})
    if unknown:
        print('warning: no sound for', ', '.join(unknown), '(not in foley.KNOWN, so these events are silent)')
    n = int(total * SR)
    L, R = np.zeros(n + SR, np.float32), np.zeros(n + SR, np.float32)
    for i, (t, name, kw) in enumerate(evs):
        x = one(name, kw, i).astype(np.float32)
        a = int(max(0, t) * SR)
        b = min(len(L), a + len(x))
        pan = (rng_for('pan', i).random() - 0.5) * 0.24
        L[a:b] += x[:b - a] * (1 - pan)
        R[a:b] += x[:b - a] * (1 + pan)
    wet = 10 ** (-15 / 20.0)
    L += wet * oaconvolve(L, room_ir(1).astype(np.float32))[:len(L)]      # overlap-add: a 24-minute track will not fit a single FFT
    R += wet * oaconvolve(R, room_ir(2).astype(np.float32))[:len(R)]
    st = np.stack([L[:n], R[:n]], 1)
    del L, R
    st *= 0.85 / np.abs(st).max()
    np.tanh(st / 0.8, out=st)
    st *= 0.8                                  # soft knee on the few biggest hits; everything else passes untouched
    tt = np.arange(n, dtype=np.float32) / SR
    gain = np.clip(tt / 1.5, 0, 1) * (1 - 0.35 * np.clip((tt - total * 0.55) / (total * 0.2), 0, 1)) * np.clip((total - 0.9 - tt) / 1.0, 0, 1)
    del tt
    for c, sd in ((0, 1), (1, 2)):            # room tone: 110 to 520 Hz body. One 44 s block, periodic by construction, tiled.
        blk = tnoise(rng_for('tone', sd), 2 ** 21, -3, 110, 520)
        blk = (blk / blk.std() * 10 ** (-45 / 20.0)).astype(np.float32)
        st[:, c] += np.tile(blk, n // len(blk) + 1)[:n] * gain
    print('events', len(evs), 'dur %.2f' % total, 'rms dBFS %.1f' % (20 * np.log10(np.sqrt(np.mean(st[::7] ** 2)))))
    w = wave.open(out + 'foley_bus.wav', 'wb')
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()
    json.dump(dict(offsets=dict(zip(order, off)), total=total), open(out + 'timeline.json', 'w'))
