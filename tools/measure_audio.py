"""Numbers for judging a sound without hearing it. Standalone: numpy and the standard library.

    python tools/measure_audio.py take.wav other.wav         one line per file: its loudest events, and its long-term balance
    python tools/measure_audio.py samples/ impact_wood_medium,book_place
                                                             medians over every take of those kinds in a sample folder

What the columns mean, and what recorded desk foley measures (Kenney impact and book samples):
    cen      spectral centroid. Soft impacts sit at a few hundred Hz.
    bands    share of energy per band, in percent. Real impacts carry almost nothing above 2 kHz.
             A sound with a large 2-5k share reads as harsh.
    tonal    how far the strongest narrow peak stands over its octave. Real knocks: 5 to 10 dB.
             A synthesized sound with one sine in it shows 11 dB or more and reads as a beep.
    slope    dB per octave from 200 Hz to 8 kHz.
    t20      milliseconds for an event to fall 20 dB. Real knocks and clicks: 8 to 31 ms. Long rings sound synthetic.

Measure the reference recordings first, then tune the new sound to the same numbers. Then get a person to listen:
the numbers catch harshness and beeps, and nothing else."""
import sys, os, re, wave, collections
import numpy as np

EDGES = [20, 250, 1000, 2000, 5000, 10000, 24000]


def load(path):
    w = wave.open(path, 'rb')
    sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
    a = np.frombuffer(w.readframes(n), dtype={1: np.uint8, 2: np.int16, 4: np.int32}[sw]).astype(np.float64)
    a = a.reshape(-1, ch).mean(1) / float(2 ** (8 * sw - 1))
    return a, sr


def metrics(x, sr):
    """x: one event or steady stretch. Returns centroid, band shares, tonal peak (dB over local median), slope dB/oct, t20 ms."""
    x = x - x.mean()
    n = len(x)
    if n < 256 or np.abs(x).max() < 1e-5:
        return None
    w = np.ones(n)
    k5 = min(n // 4, int(sr * 0.005))          # 5 ms tapers only: a Hann window would zero out the attack
    w[:k5] = np.linspace(0, 1, k5); w[-k5:] = np.linspace(1, 0, k5)
    X = np.abs(np.fft.rfft(x * w)) ** 2
    f = np.fft.rfftfreq(n, 1.0 / sr)
    tot = X[f > 20].sum() + 1e-20
    cen = float((f * X)[f > 20].sum() / tot)
    shares = [float(X[(f >= a) & (f < b)].sum() / tot) for a, b in zip(EDGES[:-1], EDGES[1:])]
    # tonal peak: smooth to ~1/24 octave, compare each point with the median of its octave neighbourhood
    lf = np.geomspace(60, min(12000, sr / 2.2), 400)
    cs = np.concatenate([[0], np.cumsum(X)])
    def band(lo, hi):
        i0, i1 = np.searchsorted(f, lo), np.maximum(np.searchsorted(f, hi), np.searchsorted(f, lo) + 1)
        return (cs[i1] - cs[i0]) / (i1 - i0)
    nar = band(lf * 2 ** (-1 / 48.0), lf * 2 ** (1 / 48.0))
    wide = band(lf * 2 ** (-0.5), lf * 2 ** 0.5)
    pk = float(10 * np.log10((nar / (wide + 1e-30)).max()))
    # slope from third-octave levels 200 Hz..8 kHz
    tc = np.geomspace(200, 8000, 17)
    lv = 10 * np.log10(band(tc * 2 ** (-1 / 6.0), tc * 2 ** (1 / 6.0)) * tc + 1e-30)   # energy per band
    slope = float(np.polyfit(np.log2(tc), lv, 1)[0])
    # decay: time for the 3 ms envelope to fall 20 dB from its peak
    k = max(1, int(sr * 0.003))
    env = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, 'same'))
    p = int(env.argmax())
    below = np.where(env[p:] < env[p] * 0.1)[0]
    t20 = float(below[0] / sr * 1000) if len(below) else float((n - p) / sr * 1000)
    return dict(cen=cen, sh=shares, pk=pk, slope=slope, t20=t20)


def events(x, sr, n=6, win=0.17, gap=0.2):
    k = int(sr * 0.002)
    env = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, 'same'))
    out, e = [], env.copy()
    for _ in range(n):
        p = int(e.argmax())
        if e[p] < env.max() * 0.25:
            break
        a = max(0, p - int(0.02 * sr))
        out.append(x[a:a + int(win * sr)])
        e[max(0, p - int(gap * sr)):p + int(gap * sr)] = 0
    return out


def fmt(name, ms):
    ms = [m for m in ms if m]
    if not ms:
        return
    med = lambda k: float(np.median([m[k] for m in ms]))
    sh = np.median(np.array([m['sh'] for m in ms]), 0)
    print('%-22s n=%2d cen %5.0f Hz | <250 %2.0f  250-1k %2.0f  1-2k %2.0f  2-5k %2.0f  5-10k %2.0f  >10k %2.0f | tonal +%4.1f dB | slope %5.1f dB/oct | t20 %4.0f ms'
          % (name, len(ms), med('cen'), *(sh * 100), med('pk'), med('slope'), med('t20')))


def balance(x, sr, frame=8192):
    """long-term band shares of a whole file, averaged over frames spread across it"""
    step = max(frame, (len(x) - frame) // 400)
    acc = np.zeros(frame // 2 + 1)
    for i in range(0, max(1, len(x) - frame), step):
        acc += np.abs(np.fft.rfft(x[i:i + frame] * np.hanning(frame), frame)) ** 2
    f = np.fft.rfftfreq(frame, 1.0 / sr)
    tot = acc[f > 20].sum() + 1e-20
    return [float(acc[(f >= a) & (f < b)].sum() / tot) * 100 for a, b in zip(EDGES[:-1], EDGES[1:])]


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    if os.path.isdir(a[0]):                       # a sample folder: medians per kind, e.g. impact_wood_medium_000.wav -> impact_wood_medium
        want = a[1].split(',') if len(a) > 1 else None
        cat = collections.defaultdict(list)
        for fn in sorted(os.listdir(a[0])):
            c = re.sub(r'[_0-9]*\.wav$', '', fn)
            if fn.endswith('.wav') and (want is None or c in want):
                x, sr = load(os.path.join(a[0], fn))
                p = int(np.abs(x).argmax())
                s0 = max(0, p - 960)
                cat[c].append(metrics(np.concatenate([np.zeros(960), x[s0:s0 + int(0.3 * sr)]]), sr))
        for c, v in cat.items():
            fmt(c, v)
    else:
        for path in a:
            x, sr = load(path)
            fmt(os.path.basename(path)[:22], [metrics(e, sr) for e in events(x, sr)])
            print('%-22s whole file, %.1f s      | <250 %2.0f  250-1k %2.0f  1-2k %2.0f  2-5k %2.0f  5-10k %2.0f  >10k %2.0f'
                  % ('', len(x) / sr, *balance(x, sr)))
