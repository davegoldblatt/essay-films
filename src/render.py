import sys, time, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
import lib

def all_scenes():
    import scenes_a, scenes_b, scenes_c
    B = {c.name: c for c in scenes_b.SCENES_B}
    return list(scenes_a.SCENES_A) + [B['s09'], B['s10']] + list(scenes_c.SCENES_C) + [B[k] for k in ('s12b', 's13', 's14', 's15', 's16')]


def get(name):
    for c in all_scenes():
        if c.name == name:
            return c
    raise SystemExit('no scene ' + name)

OUT = ROOT + '/out/'; ST = ROOT + '/stills/'
os.makedirs(OUT, exist_ok=True); os.makedirs(ST, exist_ok=True)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'sheet':      # sheet s01 [n] [t0 t1]
        sc = get(sys.argv[2])(); n = int(sys.argv[3]) if len(sys.argv) > 3 else 12
        t0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
        t1 = float(sys.argv[5]) if len(sys.argv) > 5 else sc.dur - 0.2
        cols = 3; rows = (n + cols - 1) // cols
        sheet = np.zeros((rows * 360, cols * 640, 3), np.uint8)
        t = time.time()
        for i in range(n):
            tt = t0 + (t1 - t0) * i / max(1, n - 1)
            fr = cv2.resize(sc.frame(tt), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.putText(fr, '%.1f' % tt, (8, 350), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            sheet[(i // cols) * 360:(i // cols + 1) * 360, (i % cols) * 640:(i % cols + 1) * 640] = fr
        Image.fromarray(sheet).save(ST + sc.name + '_sheet.jpg', quality=82)
        print(sc.name, 'dur %.1f' % sc.dur, 'caps', len(sc.caps), 'sheet %.1fs' % (time.time() - t))
    elif cmd == 'still':    # still s01 t [t...]
        sc = get(sys.argv[2])()
        for a in sys.argv[3:]:
            Image.fromarray(sc.frame(float(a))).save(ST + '%s_%s.jpg' % (sc.name, a), quality=88)
        print('ok', sc.dur)
    elif cmd == 'dur':
        tot = 0
        for c in all_scenes():
            sc = c(); tot += sc.dur
            print(c.name, '%.1f' % sc.dur, len(sc.caps))
            for (a, b, tx) in sc.caps:
                if cap_sprite(tx).nlines > 2: print('   3-LINE:', tx[:60])
        print('TOTAL %.1f' % tot)
    elif cmd == 'bench':
        sc = get(sys.argv[2])(); t = time.time(); n = 0
        for i in range(0, int(sc.dur * 30), 15):
            sc.frame(i / 30.0); n += 1
        print('%.1f ms/frame' % ((time.time() - t) / n * 1000))
    elif cmd == 'order':
        names = [c.name for c in all_scenes()]
        json.dump(names, open(OUT + 'order.json', 'w'))
        open(OUT + 'list.txt', 'w').write(''.join("file '%s.mp4'\n" % n for n in names))
        print(' '.join(names))
    elif cmd == 'events':   # re-dump the event logs without rendering
        for c in all_scenes():
            sc = c()
            json.dump(dict(dur=sc.dur, frames=int(round(sc.dur * FPS)), sfx=sc.sfx, caps=sc.caps, cue=sc.cue), open(OUT + c.name + '.json', 'w'))
        print('events dumped')
    elif cmd == 'render':   # render name name ...
        lib.master()
        for nm in sys.argv[2:]:
            t = time.time()
            sc = get(nm)()
            rc, n = render_scene(sc, OUT + nm + '.mp4')
            json.dump(dict(dur=sc.dur, frames=n, sfx=sc.sfx, caps=sc.caps, cue=sc.cue), open(OUT + nm + '.json', 'w'))
            print(nm, rc, n, '%.0fs' % (time.time() - t), flush=True)
