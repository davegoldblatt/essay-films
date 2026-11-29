"""Where the music goes. Three Suno tracks by Dave, mixed from the full tracks and their stems.

  "Uneasy Silence"            under the first two acts, and again under Tier 0 and the premise
  "Curious Forward Motion"    looped under the predictions, drums stem left out. The loop changes arrangement so it
                              never just repeats: every stem for each chain's main call, keys and synth only for the
                              follow-on dominoes
  "A Quiet Morning"           under the coda, to the end
"""
import numpy as np
from essayfilm.mix import SR, rd, stems, loop, env, gain as g


def music(tl):
    n, total, off, end, J = tl.n, tl.total, tl.off, tl.end, tl.J
    chains = [nm for nm in tl.order if nm.startswith('c')]
    p0, p1 = off[chains[0]], end('s12b')                    # the predictions act
    night = rd(tl.music + 'Uneasy_Silence.wav')
    coda = rd(tl.music + 'A_Quiet_Morning.wav')
    curA = stems(tl.music + 'Curious_Forward_Motion', ('Bass', 'Guitar', 'Keyboard', 'Synth', 'Percussion'))
    curB = stems(tl.music + 'Curious_Forward_Motion', ('Keyboard', 'Synth'))
    mix = np.zeros((n, 2), np.float32)
    mix += loop(night, total) * env(n, [(2.5, p0)]) * g(-10.5)
    mix += loop(night, total, start=37.0) * env(n, [(p1, off['s15'])]) * g(-10.5)
    full = [(off[c], off[c] + J[c]['cue']['m0']) for c in chains] + [(off['s12b'], p1)]     # 'm0' is where a chain's first follow-on domino starts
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
    return mix
