"""Foley in numpy, designed blind. Reads the same event log the picture was rendered from."""
import sys, os, json, zlib, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out') + '/'
ORDER = ['s01', 's02', 's03', 's04', 's05', 's06', 's07', 's09', 's10', 's12', 's12b', 's13', 's14', 's15', 's16']


def rng_for(*k):
    return np.random.default_rng(zlib.crc32(repr(k).encode()))


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)


def lp(x, hi, order=2):
    return sosfilt(butter(order, hi, btype='low', fs=SR, output='sos'), x)


def env(n, a, d, curve=4.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d * curve / 4)


def norm(x, peak):
    m = np.abs(x).max()
    return x * (peak / m) if m > 0 else x


def one(name, kw, key):
    r = rng_for(name, key)
    vol = kw.get('vol', 1.0)
    if name == 'lamp':
        n = int(0.12 * SR)
        x = bp(r.normal(0, 1, n), 1800, 5200) * env(n, 0.0005, 0.006) + 0.6 * np.sin(2 * np.pi * 190 * np.arange(n) / SR) * env(n, 0.001, 0.03)
        return norm(x, 0.22) * vol
    if name == 'paper':
        n = int(0.22 * SR)
        x = lp(r.normal(0, 1, n), 1400 + r.random() * 900) * env(n, 0.003, 0.05) + 0.35 * bp(r.normal(0, 1, n), 2500, 7000) * env(n, 0.002, 0.03)
        return norm(x, 0.10) * vol
    if name == 'slide':
        n = int(0.7 * SR)
        t = np.linspace(0, 1, n)
        x = bp(r.normal(0, 1, n), 500, 3200) * np.sin(np.pi * t) ** 1.5
        return norm(x, 0.07) * vol
    if name == 'slap':
        n = int(0.2 * SR)
        x = bp(r.normal(0, 1, n), 900, 6000) * env(n, 0.001, 0.018) + 0.8 * np.sin(2 * np.pi * 150 * np.arange(n) / SR) * env(n, 0.002, 0.05)
        return norm(x, 0.16) * vol
    if name == 'stamp':
        n = int(0.45 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * (86 - 20 * t) * t) * env(n, 0.002, 0.13) + 0.5 * np.sin(2 * np.pi * 236 * t) * env(n, 0.001, 0.035) \
            + 0.5 * bp(r.normal(0, 1, n), 1200, 5000) * env(n, 0.0005, 0.008)
        return norm(x, 0.34) * vol
    if name == 'clack':
        n = int(0.3 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 1250 * t) * env(n, 0.0005, 0.02) + 0.6 * np.sin(2 * np.pi * 2730 * t) * env(n, 0.0005, 0.012) \
            + 0.9 * np.sin(2 * np.pi * 118 * t) * env(n, 0.002, 0.07) + 0.4 * bp(r.normal(0, 1, n), 1500, 6000) * env(n, 0.0005, 0.01)
        return norm(x, 0.2) * vol
    if name == 'tick':
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 2100 * t) * env(n, 0.0005, 0.01) + 0.5 * bp(r.normal(0, 1, n), 3000, 8000) * env(n, 0.0003, 0.003)
        return norm(x, 0.09) * vol
    if name == 'buzz':
        n = int(0.95 * SR)
        t = np.arange(n) / SR
        gate = ((t < 0.36) | ((t > 0.5) & (t < 0.88))).astype(float)
        gate = lp(gate, 60)
        x = (np.sign(np.sin(2 * np.pi * 172 * t)) * 0.5 + np.sin(2 * np.pi * 172 * t)) * gate
        x = lp(x, 900) + 0.3 * bp(r.normal(0, 1, n), 1800, 4200) * gate * (0.5 + 0.5 * np.sin(2 * np.pi * 172 * t))
        return norm(x, 0.13) * vol
    dur = kw.get('dur', 1.0)
    n = int((dur + 0.15) * SR)
    t = np.arange(n) / SR
    edge = np.minimum(1, t / 0.04) * np.minimum(1, np.maximum(0, (dur + 0.1 - t)) / 0.08)
    if name == 'write':
        kind = kw.get('kind', 'pencil')
        lo, hi, pk, rate = {'pencil': (1800, 6500, 0.045, 7.5), 'marker': (500, 2600, 0.06, 5.0), 'crayon': (700, 3400, 0.065, 5.5),
                            'pen': (3000, 9000, 0.03, 9.0)}[kind]
        k1, k2 = int((dur + 0.4) * rate) + 2, int((dur + 0.4) * 31) + 2
        m = np.interp(t, np.arange(k1) / rate, r.random(k1) ** 2)
        m2 = 0.6 + 0.4 * np.interp(t, np.arange(k2) / 31.0, r.random(k2))
        x = bp(r.normal(0, 1, n), lo, hi) * (0.15 + 0.85 * m) * m2 * edge
        return norm(x, pk) * vol
    if name == 'printer':
        ramp = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, dur - t) / 1.2)
        tick = (np.sin(2 * np.pi * 43 * t * (0.4 + 0.6 * ramp)) > 0.82).astype(float)
        x = bp(r.normal(0, 1, n), 1200, 5200) * tick * 0.8 + 0.5 * np.sin(2 * np.pi * 92 * t) + 0.35 * bp(r.normal(0, 1, n), 300, 1800)
        return norm(x * ramp, 0.075) * vol
    if name == 'whoosh':
        u = np.clip(t / max(dur, 0.05), 0, 1)
        a, b = bp(r.normal(0, 1, n), 300, 1200), bp(r.normal(0, 1, n), 1200, 5000)
        x = (a * (1 - u) + b * u) * np.sin(np.pi * u) ** 1.2
        return norm(x, 0.13) * vol
    if name == 'scan':
        x = (np.sin(2 * np.pi * 660 * t) + 0.5 * np.sin(2 * np.pi * 990 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 5.5 * t)) * edge \
            + 0.6 * bp(r.normal(0, 1, n), 5000, 9000) * edge
        return norm(x, 0.028) * vol
    if name == 'plane':
        m = 0.55 + 0.45 * np.sin(2 * np.pi * 0.45 * t) ** 2
        x = bp(r.normal(0, 1, n), 1100, 5200) * m * np.minimum(1, t / 0.5) * np.minimum(1, np.maximum(0, dur - t) / 0.8)
        return norm(x, 0.05) * vol
    return np.zeros(8)


def build():
    off, total, evs = [], 0.0, []
    for nm in ORDER:
        j = json.load(open(OUT + nm + '.json'))
        off.append(total)
        for (t, name, kw) in j['sfx']:
            evs.append((total + t, name, kw))
        total += j['frames'] / 30.0
    n = int(total * SR) + SR
    L, R = np.zeros(n), np.zeros(n)
    for i, (t, name, kw) in enumerate(evs):
        x = one(name, kw, i)
        a = int(max(0, t) * SR)
        b = min(n, a + len(x))
        pan = (rng_for('pan', i).random() - 0.5) * 0.3
        L[a:b] += x[:b - a] * (1 - pan)
        R[a:b] += x[:b - a] * (1 + pan)
    # room tone: 110-520 Hz body, two decorrelated channels, a little quieter by day
    for ch, sd in ((L, 1), (R, 2)):
        r = rng_for('room', sd)
        tone = bp(r.normal(0, 1, n), 110, 520, 2)
        tone = tone / np.sqrt(np.mean(tone ** 2)) * 10 ** (-52 / 20.0)
        tt = np.arange(n) / SR
        gain = np.minimum(1, tt / 1.5) * (1 - 0.35 * np.clip((tt - total * 0.55) / (total * 0.2), 0, 1))
        gain *= np.clip((total - 0.9 - tt) / 1.0, 0, 1)
        ch += tone * gain
    L, R = L[:int(total * SR)], R[:int(total * SR)]
    st = np.stack([L, R], 1)
    print('events', len(evs), 'dur %.2f' % total, 'peak %.3f' % np.abs(st).max(), 'rms dBFS %.1f' % (20 * np.log10(np.sqrt(np.mean(st ** 2)))))
    w = wave.open(OUT + 'foley.wav', 'wb')
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()
    json.dump(dict(offsets=dict(zip(ORDER, off)), total=total), open(OUT + 'timeline.json', 'w'))


if __name__ == '__main__':
    build()
