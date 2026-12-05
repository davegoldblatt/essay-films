"""The ./film command. Run it with no arguments for the list of commands."""
import sys, os, json, time, subprocess, hashlib, shutil, re

from . import project
from .project import ROOT

HELP = """\
./film list                               films in this repo
./film new <name> [Title of the film]     start a 16:9 essay film from films/_template
./film new-short <name> [Question hook?]  start a 9:16 vertical short from shorts/_template
./film short <spec.json> [--stills|--audit]   render (or check) a 9:16 vertical short -> out/<name>.mp4

./film <film> ingest <url_or_file>        extract embedded graphs, memes, and figures into films/<film>/assets/
./film <film> variants [--audit|--sheets|--jobs N]   render 10 escalating-variance cuts -> out/variants/REVIEW-variants.html
./film <film> dur                         scene lengths and caption counts; warns about captions that run to 3 lines
./film <film> audit                       static craft, plate-margin, eye-trace, asset, and PRODUCTION_LOG checks
./film <film> sheet <scene> [n] [t0 t1]   contact sheet of n frames into the film's stills/   (review these first)
./film <film> still <scene> <t> [t ...]   full-size frames at the given seconds into stills/
./film <film> bench <scene>               milliseconds per frame
./film <film> render [scene ...] [--jobs N]   one mp4 and one event log per scene into out/   (no names = every scene)
./film <film> assemble                    event logs -> foley -> music -> join -> mux -> checks. Makes the master.
./film <film> check                       decode, length and loudness checks on the master

./film <film> events                      rewrite the event logs from the code, without rendering
./film <film> foley                       event logs -> out/foley_bus.wav
./film <film> mix                         foley + the film's music plan -> out/final.wav
./film <film> fingerprint [scene ...]     save hashes of sample frames to work/, before changing shared code
./film <film> fingerprint --check [scene ...]   compare against the saved hashes, after changing it
"""

MASTER_AF = 'volume=3dB,alimiter=limit=0.84:level=disabled:attack=2:release=60'
SELF = [sys.executable, os.path.join(ROOT, 'film')]


def log_of(sc, frames):
    return dict(dur=sc.dur, frames=frames, sfx=sc.sfx, caps=sc.caps, cue=sc.cue)


def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode != 0:
        raise SystemExit('Stopped: `%s` exited %d' % (' '.join(map(str, cmd[:6])), r.returncode))
    return r


# ---------------------------------------------------------------- looking
def cmd_dur(film, args):
    from .engine import cap_sprite
    tot = 0
    for c in film.scenes():
        sc = c()
        tot += sc.dur
        print('%-6s %7.1f s  %3d captions' % (c.name, sc.dur, len(sc.caps)))
        for (a, b, tx) in sc.caps:
            if cap_sprite(tx).nlines > 2:
                print('       3-LINE caption (split it, or use capx):', tx[:70])
    print('TOTAL  %7.1f s  (%d:%02d)' % (tot, tot // 60, tot % 60))


def cmd_sheet(film, args):
    import numpy as np, cv2
    from PIL import Image
    os.makedirs(film.stills, exist_ok=True)
    sc = film.scene(args[0])()
    n = int(args[1]) if len(args) > 1 else 12
    t0 = float(args[2]) if len(args) > 2 else 0.3
    t1 = float(args[3]) if len(args) > 3 else sc.dur - 0.2
    cols = 3
    rows = (n + cols - 1) // cols
    sheet = np.zeros((rows * 360, cols * 640, 3), np.uint8)
    t = time.time()
    for i in range(n):
        tt = t0 + (t1 - t0) * i / max(1, n - 1)
        fr = cv2.resize(sc.frame(tt), (640, 360), interpolation=cv2.INTER_AREA)
        cv2.putText(fr, '%.1f' % tt, (8, 350), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        sheet[(i // cols) * 360:(i // cols + 1) * 360, (i % cols) * 640:(i % cols + 1) * 640] = fr
    path = film.stills + sc.name + '_sheet.jpg'
    Image.fromarray(sheet).save(path, quality=82)
    print('%s  %.1f s, %d captions  ->  %s  (%.1f s to draw)' % (sc.name, sc.dur, len(sc.caps), os.path.relpath(path, ROOT), time.time() - t))


def cmd_still(film, args):
    from PIL import Image
    os.makedirs(film.stills, exist_ok=True)
    sc = film.scene(args[0])()
    for a in args[1:]:
        path = film.stills + '%s_%s.jpg' % (sc.name, a)
        Image.fromarray(sc.frame(float(a))).save(path, quality=88)
        print(os.path.relpath(path, ROOT))


def cmd_bench(film, args):
    sc = film.scene(args[0])()
    t, n = time.time(), 0
    for i in range(0, int(sc.dur * 30), 15):
        sc.frame(i / 30.0)
        n += 1
    print('%.1f ms/frame' % ((time.time() - t) / n * 1000))


# ---------------------------------------------------------------- rendering
def cmd_events(film, args):
    """order.json, list.txt and one event log per scene, from the code as it is now. No rendering."""
    from .engine import FPS
    os.makedirs(film.out, exist_ok=True)
    names = []
    for c in film.scenes():
        sc = c()
        json.dump(log_of(sc, int(round(sc.dur * FPS))), open(film.out + c.name + '.json', 'w'))
        names.append(c.name)
    json.dump(names, open(film.out + 'order.json', 'w'))
    open(film.out + 'list.txt', 'w').write(''.join("file '%s.mp4'\n" % n for n in names))
    print(' '.join(names))


def cmd_render(film, args):
    from .engine import render_scene
    jobs, names, it = 1, [], iter(args)
    for a in it:
        if a == '--jobs':
            jobs = int(next(it))
        elif a.startswith('--jobs='):
            jobs = int(a.split('=')[1])
        elif a != 'all':
            names.append(a)
    names = names or [c.name for c in film.scenes()]
    for nm in names:
        film.scene(nm)                                   # fail on a typo before an hour of rendering, not after
    os.makedirs(film.out, exist_ok=True)
    if jobs > 1 and len(names) > 1:
        return render_parallel(film, names, jobs)
    src, failed = film.source_hash(), []
    for nm in names:
        t = time.time()
        rec = film.out + nm + '.render.json'
        if os.path.exists(rec):
            os.remove(rec)                               # no record while the file is in doubt
        sc = film.scene(nm)()
        rc, n = render_scene(sc, film.out + nm + '.mp4')
        if rc != 0:
            failed.append(nm)
            print('%s FAILED: the encoder exited %d' % (nm, rc), flush=True)
            continue
        json.dump(log_of(sc, n), open(film.out + nm + '.json', 'w'))
        json.dump(dict(frames=n, src=src, at=time.strftime('%Y-%m-%d %H:%M:%S')), open(rec, 'w'))
        print('%-6s %6d frames  %4.0f s' % (nm, n, time.time() - t), flush=True)
    if failed:
        raise SystemExit('Not rendered: ' + ' '.join(failed))


def render_parallel(film, names, jobs):
    """split the scenes over `jobs` worker processes, longest first, so the workers finish together"""
    from . import desk
    desk.master()                                        # build the shared wood texture once, before the workers race for it
    weight = {}
    for nm in names:
        p = film.out + nm + '.json'
        weight[nm] = json.load(open(p))['frames'] if os.path.exists(p) else 900
    bins = [[] for _ in range(jobs)]
    for nm in sorted(names, key=lambda k: -weight[k]):
        min(bins, key=lambda b: sum(weight[k] for k in b)).append(nm)
    procs = [subprocess.Popen(SELF + [film.name, 'render'] + sorted(b, key=names.index)) for b in bins if b]
    if any(p.wait() != 0 for p in procs):
        raise SystemExit('A render worker failed. Scroll up for which scene.')


# ---------------------------------------------------------------- sound and the master
def cmd_foley(film, args):
    from . import foley
    foley.build(film.out)


def cmd_mix(film, args):
    from . import mix
    mix.build(film)


def frames_in(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', path],
                       capture_output=True, text=True)
    return int(r.stdout.strip() or -1)


def cmd_assemble(film, args):
    run(SELF + [film.name, 'events'], stdout=subprocess.DEVNULL)          # each step in its own process: the foley needs the memory
    names = json.load(open(film.out + 'order.json'))
    missing = [n for n in names if not os.path.isfile(film.out + n + '.mp4')]
    if missing:
        raise SystemExit('Not rendered yet: %s\n  ./film %s render %s' % (' '.join(missing), film.name, ' '.join(missing)))
    half = [n for n in names if os.path.exists(film.out + n + '.part.mp4')]
    if half:
        raise SystemExit('Half-written renders (a render is running, or one died): ' + ' '.join(n + '.part.mp4' for n in half))
    wrong = []
    for n in names:
        want, have = json.load(open(film.out + n + '.json'))['frames'], frames_in(film.out + n + '.mp4')
        if want != have:
            wrong.append('%s.mp4 has %d frames, the scene is now %d' % (n, have, want))
    if wrong:
        raise SystemExit('These scenes changed length since they were rendered. Render them again:\n  ' + '\n  '.join(wrong))
    src, old = film.source_hash(), []
    for n in names:
        rec = film.out + n + '.render.json'
        if not os.path.exists(rec) or json.load(open(rec)).get('src') != src:
            old.append(n)
    if old:
        print('note: rendered before the latest code edit, or with no render record: %s\n'
              '      Fine if the edit did not touch them. If unsure, render them again.' % ' '.join(old))
    run(SELF + [film.name, 'foley'])
    run(SELF + [film.name, 'mix'])
    ff = ['ffmpeg', '-nostdin', '-y', '-loglevel', 'error']
    run(ff + ['-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'silent.mp4'], cwd=film.out)     # join without re-encoding
    part = film.master.replace('.mp4', '.part.mp4')
    run(ff + ['-i', 'silent.mp4', '-i', 'final.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
              '-af', getattr(film.mod, 'MASTER_AF', MASTER_AF), '-c:a', 'aac', '-b:a', '256k', '-ar', '48000',
              '-shortest', '-movflags', '+faststart', part], cwd=film.out)
    os.replace(part, film.master)
    os.remove(film.out + 'silent.mp4')
    cmd_check(film, [])


def cmd_check(film, args):
    """A clean decode says the file is whole. It says nothing about whether the film is any good."""
    m = film.master
    if not os.path.isfile(m):
        raise SystemExit('No master yet: ./film %s assemble' % film.name)
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', m, '-f', 'null', '-'], capture_output=True, text=True)
    ok = r.returncode == 0 and not r.stderr.strip()
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'csv=p=0', m], capture_output=True, text=True)
    dur, size = p.stdout.strip().split(',')
    e = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', m, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr[-700:]            # only the summary: the per-frame lines run to megabytes
    g = lambda k: (re.findall(r'^\s+%s:\s+(-?[\d.]+)' % k, e, re.M) or ['?'])[-1]
    dur = float(dur)
    print('%s' % os.path.relpath(m, ROOT))
    print('  decode   %s' % ('clean' if ok else 'ERRORS: ' + r.stderr.strip()[:300]))
    print('  length   %d:%04.1f, %d frames, %.0f MB' % (dur // 60, dur % 60, frames_in(m), int(size) / 1e6))
    print('  loudness %s LUFS integrated, range %s LU, true peak %s dBFS' % (g('I'), g('LRA'), g('Peak')))
    if not ok:
        raise SystemExit(1)


# ---------------------------------------------------------------- guarding shared code
def cmd_fingerprint(film, args):
    """Hash a few frames and the event log of each scene. Same machine, same libraries: the hashes are not portable."""
    from .engine import FPS
    check = '--check' in args
    names = [a for a in args if not a.startswith('--')] or [c.name for c in film.scenes()]
    os.makedirs(os.path.join(ROOT, 'work'), exist_ok=True)
    path = os.path.join(ROOT, 'work', film.name + '.fingerprint.json')
    saved = json.load(open(path)) if os.path.exists(path) else {}
    if check and not saved:
        raise SystemExit('Nothing saved to compare with. Run `./film %s fingerprint` before you change the code.' % film.name)
    changed = []
    for nm in names:
        sc = film.scene(nm)()
        n = int(round(sc.dur * FPS))
        now = dict(events=hashlib.sha1(json.dumps(log_of(sc, n), sort_keys=True, default=str).encode()).hexdigest(), frames={})
        for f in (0.03, 0.25, 0.5, 0.75, 0.97):
            i = int(n * f)
            now['frames'][str(i)] = hashlib.sha1(sc.frame(i / FPS).tobytes()).hexdigest()
        if check:
            was = saved.get(nm)
            if was is None:
                print('%-6s not in the saved fingerprint' % nm, flush=True)
            elif was == now:
                print('%-6s same' % nm, flush=True)
            else:
                diff = [k for k in now['frames'] if was['frames'].get(k) != now['frames'][k]]
                what = (['timing or sound events'] if was['events'] != now['events'] else []) + (['frames ' + ' '.join(diff)] if diff else [])
                print('%-6s CHANGED: %s' % (nm, ', '.join(what)), flush=True)
                changed.append(nm)
        else:
            saved[nm] = now
            print('%-6s saved' % nm, flush=True)
    if check:
        if changed:
            raise SystemExit('Changed: %s. Look at them: ./film %s sheet <scene>' % (' '.join(changed), film.name))
        print('No change in %d scene%s.' % (len(names), '' if len(names) == 1 else 's'))
    else:
        json.dump(saved, open(path, 'w'), indent=1, sort_keys=True)
        print('->', os.path.relpath(path, ROOT))


# ---------------------------------------------------------------- films
def cmd_list():
    ns = project.names()
    if not ns:
        print('No films yet. ./film new <name>')
    for n in ns:
        f = project.load(n)
        print('%-16s %s' % (n, f.title))


def cmd_new(args):
    if not args or not re.fullmatch(r'[a-z][a-z0-9_]*', args[0]):
        raise SystemExit('./film new <name> [Title]   The name is a folder and a Python-friendly word: lowercase letters, digits, underscores.')
    name, title = args[0], ' '.join(args[1:]) or args[0].replace('_', ' ').title()
    dst = os.path.join(project.FILMS, name)
    if os.path.exists(dst):
        raise SystemExit('films/%s already exists.' % name)
    shutil.copytree(os.path.join(project.FILMS, '_template'), dst, ignore=shutil.ignore_patterns('out', 'stills', '__pycache__'))
    for fn in ('film.py', 'README.md', 'PRODUCTION_LOG.md'):
        p = os.path.join(dst, fn)
        if os.path.exists(p):
            s = open(p).read().replace("'Untitled Essay Film'", repr(title)).replace('Untitled Essay Film', title).replace('_template', name)
            open(p, 'w').write(s)
    os.makedirs(os.path.join(dst, 'music'), exist_ok=True)
    print('films/%s is ready. Next:\n'
          '  1. Read 5-8 primary sources + run `./film %s ingest <essay_url>`\n'
          '  2. Build V01..V10 in films/%s/variants.py (low variance -> wildcard) & log in PRODUCTION_LOG.md\n'
          '  3. `./film %s variants --sheets` then `./film %s variants --jobs 4` -> STOP & show REVIEW-variants.html to Dave\n'
          '  4. Synthesize Dave\'s base pick + favorite parts from V01..V10 into full scenes, then `./film %s render && ./film %s assemble`'
          % (name, name, name, name, name, name, name))


def cmd_audit(film, args):
    from . import craft
    rep = craft.audit_film(film)
    for w in rep['warnings']:
        print('  warn: ', w)
    for e in rep['errors']:
        print('  ERROR:', e)
    print('%s: %d error(s), %d craft warning(s)' % (film.name, len(rep['errors']), len(rep['warnings'])))
    if rep['errors']:
        raise SystemExit(1)


def cmd_new_short(args):
    if not args or not re.fullmatch(r'[a-z][a-z0-9_-]*', args[0]):
        raise SystemExit('./film new-short <name> [Hook question?]')
    name = args[0]
    hook = ' '.join(args[1:]) or 'What happens when verification outruns understanding?'
    shorts_root = os.path.join(ROOT, 'shorts')
    dst = os.path.join(shorts_root, name)
    if os.path.exists(dst):
        raise SystemExit('shorts/%s already exists.' % name)
    shutil.copytree(os.path.join(shorts_root, '_template'), dst, ignore=shutil.ignore_patterns('out', '__pycache__'))
    for fn in ('short.json', 'README.md'):
        p = os.path.join(dst, fn)
        if os.path.exists(p):
            s = open(p).read().replace('_template', name).replace('Why circle a stamped proof in red?', hook)
            open(p, 'w').write(s)
    print('shorts/%s is ready. Next:\n  ./film short shorts/%s/short.json --audit\n  ./film short shorts/%s/short.json --stills\n  ./film short shorts/%s/short.json' % (name, name, name, name))


def cmd_short(args):
    from . import shorts
    if not args:
        raise SystemExit('./film short <spec.json> [--stills | --audit]')
    spec_path = [a for a in args if not a.startswith('--')][0]
    rc = shorts.render_short(spec_path, stills_only=('--stills' in args), audit_only=('--audit' in args))
    if rc != 0:
        raise SystemExit(rc)


def cmd_ingest(film, args):
    if not args:
        raise SystemExit('./film %s ingest <essay_url_or_html_or_md_or_pdf>' % film.name)
    from tools import ingest_essay
    assets_dir = os.path.join(film.dir, 'assets')
    manifest = ingest_essay.ingest(args[0], assets_dir)
    print('Extracted %d image(s) -> %s/manifest.json' % (len(manifest), os.path.relpath(assets_dir, ROOT)))
    for m in manifest:
        prop_fn = 'P.figure_sheet' if m['role'] == 'graph' else 'P.meme_card'
        print("  %s (%dx%d, %s): %s(s.asset('%s'))  |  short: \"fit\": \"card\"" %
              (m['id'], m['width'], m['height'], m['role'], prop_fn, m['file']))


def cmd_variants(film, args):
    from . import variants
    audit_only = ('--audit' in args) or ('audit' in args)
    sheets_only = ('--sheets' in args) or ('sheet' in args) or ('sheets' in args)
    worker = '--worker' in args
    jobs, names, it = 1, [], iter(args)
    for a in it:
        if a == '--jobs':
            jobs = int(next(it))
        elif a.startswith('--jobs='):
            jobs = int(a.split('=')[1])
        elif a not in ('--audit', 'audit', '--sheets', 'sheet', 'sheets', 'render', '--worker', 'all'):
            names.append(a)
    if audit_only:
        rep = variants.audit_variants(film)
        for w in rep['warnings']:
            print('  warn: ', w)
        for e in rep['errors']:
            print('  ERROR:', e)
        print('%s variants (%d): %d error(s), %d warning(s)' % (
            film.name, len(rep['classes']), len(rep['errors']), len(rep['warnings'])))
        if rep['errors']:
            raise SystemExit(1)
        return
    if sheets_only:
        variants.sheet_variants(film, names or None)
        return
    variants.render_variants(film, names or None, jobs=jobs, worker=worker)


COMMANDS = dict(ingest=cmd_ingest, variants=cmd_variants, dur=cmd_dur, audit=cmd_audit, sheet=cmd_sheet, still=cmd_still, bench=cmd_bench, events=cmd_events, render=cmd_render,
                foley=cmd_foley, mix=cmd_mix, assemble=cmd_assemble, check=cmd_check, fingerprint=cmd_fingerprint)
NEEDS_SCENE = ('sheet', 'still', 'bench')


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] in ('-h', '--help', 'help'):
        print(HELP, end='')
        return
    if a[0] == 'list':
        return cmd_list()
    if a[0] == 'new':
        return cmd_new(a[1:])
    if a[0] == 'new-short':
        return cmd_new_short(a[1:])
    if a[0] == 'short':
        return cmd_short(a[1:])
    if len(a) < 2 or a[1] not in COMMANDS:
        raise SystemExit(HELP + '\nUnknown command: %s' % ' '.join(a))
    if a[1] in NEEDS_SCENE and len(a) < 3:
        raise SystemExit('./film %s %s <scene> ...   Scenes: ./film %s dur' % (a[0], a[1], a[0]))
    COMMANDS[a[1]](project.load(a[0]), a[2:])
