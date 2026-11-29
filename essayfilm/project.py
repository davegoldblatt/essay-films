"""A film is a folder under films/ that holds a film.py. This module finds it, loads it, and gives it its paths.

film.py must define:
    TITLE            the film's title
    scenes()         the scene classes, in running order
and may define:
    music(tl)        returns the music bus for the whole film (see essayfilm/mix.py), or leave it out for no music
    MASTER           file name of the finished film inside out/ (default: <folder name>.mp4)
"""
import os, sys, importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILMS = os.path.join(ROOT, 'films')
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def names():
    """films in the repo, without the template"""
    if not os.path.isdir(FILMS):
        return []
    return sorted(d for d in os.listdir(FILMS) if not d.startswith(('_', '.')) and os.path.isfile(os.path.join(FILMS, d, 'film.py')))


class Film:
    def __init__(self, name):
        self.name = name
        self.dir = os.path.join(FILMS, name)
        if not os.path.isfile(os.path.join(self.dir, 'film.py')):
            raise SystemExit('No film called "%s": expected %s. Films here: %s' % (
                name, os.path.join('films', name, 'film.py'), ', '.join(names()) or 'none yet'))
        self.out = os.path.join(self.dir, 'out') + '/'          # renders, event logs, audio buses, the master. Not in git.
        self.stills = os.path.join(self.dir, 'stills') + '/'    # contact sheets and single frames. Not in git.
        self.music = os.path.join(self.dir, 'music') + '/'      # this film's tracks and stems. In git.
        self._mod = None

    @property
    def mod(self):
        if self._mod is None:
            if self.dir not in sys.path:
                sys.path.insert(0, self.dir)                    # film.py imports its own scene files by bare name
            spec = importlib.util.spec_from_file_location('film_' + self.name.strip('_'), os.path.join(self.dir, 'film.py'))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            self._mod = m
        return self._mod

    @property
    def title(self):
        return getattr(self.mod, 'TITLE', self.name)

    @property
    def master(self):
        return self.out + getattr(self.mod, 'MASTER', self.name + '.mp4')

    def scenes(self):
        cs = list(self.mod.scenes())
        seen = set()
        for c in cs:
            if c.name in seen:
                raise SystemExit('Two scenes are both named "%s". Scene names are file names: make them unique.' % c.name)
            seen.add(c.name)
        return cs

    def scene(self, name):
        for c in self.scenes():
            if c.name == name:
                return c
        raise SystemExit('No scene "%s" in %s. Scenes: %s' % (name, self.name, ' '.join(c.name for c in self.scenes())))

    def source_hash(self):
        """one hash over the toolkit's code and this film's code, to tell whether a render predates an edit"""
        import hashlib
        h = hashlib.sha1()
        for d in (os.path.join(ROOT, 'essayfilm'), self.dir):
            for f in sorted(os.listdir(d)):
                if f.endswith('.py'):
                    h.update(f.encode())
                    h.update(open(os.path.join(d, f), 'rb').read())
        return h.hexdigest()[:16]


def load(name):
    return Film(name)
