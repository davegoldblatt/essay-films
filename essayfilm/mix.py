"""Music under the foley, and the final mix.

The toolkit owns the plumbing: reading tracks, looping them, fading sections in and out, adding the foley bus,
writing the WAVs. The film owns the plan: a `music(tl)` function in its film.py that returns one stereo float32
array for the whole film. See films/aeon/score.py for a worked plan.

Everything is 48 kHz stereo float32. Times are seconds from the start of the film."""
import os, json, wave
import numpy as np

SR = 48000
FPS = 30            # same as engine.FPS; kept here so the audio steps do not load the drawing code


def rd(path):
    """a 16-bit WAV as float32 stereo"""
    w = wave.open(path, 'rb')
    if w.getsampwidth() != 2 or w.getframerate() != SR:
        raise SystemExit('%s is %d-bit at %d Hz. Convert it first: ffmpeg -i in.wav -ar 48000 -c:a pcm_s16le out.wav'
                         % (path, w.getsampwidth() * 8, w.getframerate()))
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    a = a.reshape(-1, w.getnchannels())
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)


def stems(folder, keep):
    """sum the stems in `folder` whose file names contain any of the words in `keep`"""
    out = None
    for f in sorted(os.listdir(folder)):
        if any(k in f for k in keep):
            a = rd(os.path.join(folder, f))
            out = a.copy() if out is None else out[:min(len(out), len(a))] + a[:min(len(out), len(a))]
    if out is None:
        raise SystemExit('No stems in %s match %s' % (folder, keep))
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


def gain(db):
    return 10 ** (db / 20.0)


class Timeline:
    """Where every scene sits in the finished film. Built from the event logs, so it follows the picture exactly.

    tl.order        scene names in running order
    tl.off[name]    start of a scene, seconds
    tl.end(name)    end of a scene
    tl.cue(name, k) a named moment inside a scene (every cap() and hold() key, plus anything a scene puts in self.cue)
    tl.total, tl.n  length of the film in seconds and in samples
    tl.music        this film's music folder, with a trailing slash
    """

    def __init__(self, film):
        self.order = json.load(open(film.out + 'order.json'))
        self.J = {nm: json.load(open(film.out + nm + '.json')) for nm in self.order}
        self.off, t = {}, 0.0
        for nm in self.order:
            self.off[nm] = t
            t += self.J[nm]['frames'] / float(FPS)
        self.total = t
        self.n = int(t * SR)
        self.music = film.music

    def end(self, nm):
        return self.off[nm] + self.J[nm]['frames'] / float(FPS)

    def cue(self, nm, key):
        return self.off[nm] + self.J[nm]['cue'][key]

    def silence(self):
        return np.zeros((self.n, 2), np.float32)


def _write(path, a):
    w = wave.open(path, 'wb')
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def build(film):
    """foley_bus.wav (+ the film's music plan, if it has one) -> music_bus.wav and final.wav"""
    tl = Timeline(film)
    plan = getattr(film.mod, 'music', None)
    mix = plan(tl) if plan else None
    fo = rd(film.out + 'foley_bus.wav')[:tl.n]
    assert abs(len(fo) - tl.n) < SR, 'foley and timeline disagree: %d vs %d samples. Rebuild the foley.' % (len(fo), tl.n)
    final = fo.copy() if mix is None else mix[:len(fo)] + fo
    pk = np.abs(final).max()
    if pk > 0.84:
        final *= 0.84 / pk
    if mix is not None:
        _write(film.out + 'music_bus.wav', mix)
    _write(film.out + 'final.wav', final)
    print('%s: %.1f s, peak before scaling %.2f' % ('music + foley' if mix is not None else 'foley only, no music plan', tl.total, pk))
