"""Lay Dave's Suno tracks under the foley. Sections follow the scene timeline; the predictions loop changes
arrangement (fuller for each chain's main call, keys and synth only for the follow-on dominoes) so it never just repeats."""
import os, json, wave
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, MUS = ROOT + '/out/', ROOT + '/music/'


def rd(path):
    w = wave.open(path, 'rb')
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    a = a.reshape(-1, w.getnchannels())
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)


def stems(folder, keep):
    out = None
    for f in sorted(os.listdir(MUS + folder)):
        if any(k in f for k in keep):
            a = rd(MUS + folder + '/' + f)
            out = a.copy() if out is None else out[:min(len(out), len(a))] + a[:min(len(out), len(a))]
    return out


def loop(x, total, start=0.0, xf=4.0):
    """tile a track to `total` seconds with equal-power crossfades at the seam"""
    n, k = int(total * SR), int(xf * SR)
    x = np.roll(x, -int(start * SR), 0) if start else x
    P = len(x) - k
    out = np.zeros((n + len(x), 2), np.float32)
    ramp = np.sin(np.linspace(0, np.pi / 2, k, dtype=np.float32))[:, None]
    i = 0
    while i * P < n:
        seg_ = x.copy()
        if i:
            seg_[:k] *= ramp
        seg_[-k:] *= ramp[::-1]
        out[i * P:i * P + len(x)] += seg_
        i += 1
    return out[:n]


def env(n, spans, fade=3.0):
    """1 inside each (t0, t1) span with `fade`-second ramps centred on the edges"""
    t = np.arange(n, dtype=np.float32) / SR
    e = np.zeros(n, np.float32)
    for a, b in spans:
        e = np.maximum(e, np.clip((t - a) / fade + 0.5, 0, 1) * np.clip((b - t) / fade + 0.5, 0, 1))
    return (np.sin(e * np.pi / 2) ** 2)[:, None]


def build():
    order = json.load(open(OUT + 'order.json'))
    J = {nm: json.load(open(OUT + nm + '.json')) for nm in order}
    off, t = {}, 0.0
    for nm in order:
        off[nm] = t
        t += J[nm]['frames'] / 30.0
    total = t
    n = int(total * SR)
    end = lambda nm: off[nm] + J[nm]['frames'] / 30.0
    chains = [nm for nm in order if nm.startswith('c')]
    p0, p1 = off[chains[0]], end('s12b')
    night = rd(MUS + 'Uneasy_Silence.wav')
    coda = rd(MUS + 'A_Quiet_Morning.wav')
    curA = stems('Curious_Forward_Motion', ('Bass', 'Guitar', 'Keyboard', 'Synth', 'Percussion'))
    curB = stems('Curious_Forward_Motion', ('Keyboard', 'Synth'))
    g = lambda db: 10 ** (db / 20.0)
    mix = np.zeros((n, 2), np.float32)
    mix += loop(night, total) * env(n, [(2.5, p0)]) * g(-10.5)
    mix += loop(night, total, start=37.0) * env(n, [(p1, off['s15'])]) * g(-10.5)
    full = [(off[c], off[c] + J[c]['cue']['m0']) for c in chains] + [(off['s12b'], p1)]
    spare = [(off[c] + J[c]['cue']['m0'], end(c)) for c in chains]
    sh = int(p0 * SR)
    for bus, spans, db in ((curA, full, -8.0), (curB, spare, -8.0)):
        lp = np.zeros((n, 2), np.float32)
        sg = loop(bus, total - p0 + 1)
        m = min(len(sg), n - sh)
        lp[sh:sh + m] = sg[:m]
        mix += lp * env(n, spans) * g(db)
    cd = np.zeros((n, 2), np.float32)
    k = int(off['s15'] * SR)
    cd[k:k + len(coda)] = coda[:n - k]
    tt = np.arange(n, dtype=np.float32) / SR
    mix += cd * env(n, [(off['s15'], total + 9)]) * g(-7.5) * np.clip((total - 0.6 - tt) / 5.0, 0, 1)[:, None]
    fo = rd(OUT + 'mast.wav')[:n]
    assert abs(len(fo) - n) < SR, 'foley and timeline disagree: %d vs %d' % (len(fo), n)
    final = mix[:len(fo)] + fo
    pk = np.abs(final).max()
    if pk > 0.84:
        final *= 0.84 / pk
    for nm, a in (('music_bus.wav', mix), ('final.wav', final)):
        w = wave.open(OUT + nm, 'wb')
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
        w.close()
    print('total %.1f s, peak before scaling %.2f' % (total, pk))


if __name__ == '__main__':
    build()
