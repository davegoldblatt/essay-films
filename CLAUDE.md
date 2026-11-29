# essay-films: notes for agents

This repo turns Dave Goldblatt's essays into films drawn entirely in Python. `essayfilm/` is the shared toolkit.
Each film is a folder under `films/`. `films/aeon` is the first one and the worked example.

Read `docs/GOTCHAS.md` before you start a film or touch the toolkit. Read `docs/MAKING_A_FILM.md` for the process.

## Commands

    ./film                                  # lists every command
    ./film list
    ./film new <name> "Title"               # copies films/_template
    ./film <film> dur                       # scene lengths; flags captions that wrap to three lines
    ./film <film> sheet <scene> [n] [t0 t1] # contact sheet -> films/<film>/stills/
    ./film <film> still <scene> <t> ...     # full-size frames
    ./film <film> render [scene ...] [--jobs N]
    ./film <film> assemble                  # foley + music + join + mux + checks -> films/<film>/out/<film>.mp4
    ./film <film> fingerprint [--check] [scene ...]

## Rules

1. **Look before you render.** Contact sheets for layout, full-size stills for text. A full render comes after both.
2. **Do not claim what you did not do.** You have not watched a film at speed and you cannot hear. Say which
   checks were stills, which were measurements, and what still needs a person. Put the weaknesses first.
3. **The toolkit is shared.** Before changing anything in `essayfilm/`, run `./film aeon fingerprint` (name a few
   scenes to keep it quick). After, run `./film aeon fingerprint --check`. A published film must not change by
   accident. Film-specific props, sounds and tricks go in the film's folder until a second film wants them.
4. **The words on screen are Dave's.** Captions are his sentences, trimmed. His writing rules apply to captions and
   to anything written in his voice: no em dashes, no "not X but Y" setups, no stacked abstract nouns, varied
   sentence length. Log every word on screen that is not from the essay.
5. **Keep the production log.** `films/<film>/PRODUCTION_LOG.md`: who decided what, what was read, what was
   rejected and why, bugs, and what nobody has watched or heard.
6. **Never re-encode picture to change sound.** One mp4 per scene, joined with `-c copy`.
7. **Long jobs run in the background.** `nohup ./film <film> render --jobs 2 > work/render.log 2>&1 &`, then poll.
8. **Nothing goes public without Dave saying so.** Queue it, leave the tabs open, wait. In anything published under
   his name, lead with what is in the film, and keep your own caveats out of his voice.

## Layout

    essayfilm/   engine.py (drawing), desk.py (the desk world), props.py, foley.py, mix.py, project.py, cli.py
    films/<film>/film.py        title, scene order, music plan
    films/<film>/base.py        what every scene of the film shares
    films/<film>/music/         tracks and stems, 48 kHz 16-bit WAV, in git
    films/<film>/out/, stills/  rebuilt from code, not in git
    samples/, fonts/            shared, open-licensed
    work/                       scratch and caches, not in git

## Checking your work

- `./film _template render && ./film _template assemble` exercises the whole pipeline in about a minute.
- `./film aeon assemble` from existing scene renders must reproduce the published master: 43,158 frames, 23:58.6,
  -22.3 LUFS, -1.4 dBFS true peak.
- When you hit a new gotcha, add it to `docs/GOTCHAS.md` in the same change.
