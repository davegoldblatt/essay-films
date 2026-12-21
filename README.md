# essay-films

A toolkit for turning written essays into films, drawn entirely in Python. No footage, no image or video model:
every frame is computed, the sound effects are built from the picture's own event log, and one command joins it all
into a finished file.

Each film is a folder. The toolkit is shared.

| Film | Essay | Length | Watch |
| --- | --- | --- | --- |
| [`films/aeon`](films/aeon) | [What to Expect From Aeon](https://davesquickhits.substack.com/p/what-to-expect-from-aeon), Quick Hits, Nov 2026 | 23:58 | [YouTube](https://youtu.be/qYpzRWO-CB4) |
| [`films/prayer`](films/prayer) | [The AI Skeptic's Prayer](https://davesquickhits.substack.com/p/the-ai-skeptics-prayer), Quick Hits, Dec 2026 | 4:38 | [YouTube](https://youtu.be/L_cCIdJbBAU) |

## Start the next one

    pip install -r requirements.txt          # plus ffmpeg on PATH
    ./film new my_essay "The Essay's Title"  # copies films/_template (with variants.py + PRODUCTION_LOG.md)
    ./film my_essay ingest <url_or_file>     # extracts essay graphs, memes, and screenshots -> assets/
    ./film my_essay variants --sheets        # contact sheets + 10-variant board -> stills/variants/board.jpg
    ./film my_essay variants --jobs 4        # renders 10 increasing-variance cuts -> out/variants/REVIEW-variants.html
    ./film my_essay audit                    # static craft, plate-margin, eye-trace, asset, and synthesis checks
    ./film my_essay sheet s01                # contact sheet of scene s01 -> films/my_essay/stills/
    ./film my_essay render --jobs 2          # one mp4 per scene -> films/my_essay/out/
    ./film my_essay assemble                 # foley, music, join, mux, checks -> films/my_essay/out/my_essay.mp4

    # Or build a 9:16 vertical Quick Hits short:
    ./film new-short my_short "Why does a stamped proof still need a red marker?"
    ./film short shorts/my_short/short.json --stills
    ./film short shorts/my_short/short.json  # -> shorts/my_short/out/my_short.mp4 (-14 LUFS)

The template is a working 23-second film whose two scenes use most of the toolkit. Render it, read
`films/my_essay/scenes.py`, then replace the scenes with your own. `./film` with no arguments lists every command.

Before you start, read [docs/CRAFT.md](docs/CRAFT.md) (visual rhetoric, pacing, eye-trace, motion, and sound relay),
[docs/MAKING_A_FILM.md](docs/MAKING_A_FILM.md) (the process, from essay to upload), and
[docs/GOTCHAS.md](docs/GOTCHAS.md) (what went wrong on earlier films and shorts, so it does not go wrong again).
For 9:16 social cuts, music beds, and generated clips, read:

- [docs/SHORT_FORM.md](docs/SHORT_FORM.md): 9:16 feed retention hooks, 1080x1920 safe zones, pacing, and cut rules
- [docs/MUSIC_AND_SUNO.md](docs/MUSIC_AND_SUNO.md): phone-speaker composition, Suno v6, beat mapping, stem beds, and beat-matched endings
- [docs/AI_MEDIA.md](docs/AI_MEDIA.md): restyling stills before animating, keyframe pairs, prompt traps, and clip physics QA

Agents: [CLAUDE.md](CLAUDE.md) has the short version and the rules.

## What is where

    film                    the command
    essayfilm/              the toolkit. Nothing in here knows about any particular film.
      engine.py               sprites, camera, baked plates, light, captions, the readout, the encoder pipe
      desk.py                 ready-made worlds from above (wood, cotton paper, ledger, blueprint, dark slate) with lighting
      props.py                things to put on the desk: sheets, pads, cards, figures, memes, tickets, phones, dominoes, tools
      foley.py                sound effects from the event log (recorded samples plus a little synthesis)
      mix.py                  music under the foley, and the final mix
      craft.py                static craft, plate-margin, eye-trace, pacing, and PRODUCTION_LOG checks
      variants.py             10-variant escalating-variance tournament (audit, overview board, foley-muxed review HTML)
      shorts.py               9:16 vertical short renderer (single specs and 10-variant tournaments)
      project.py, cli.py      finding a film, and the ./film commands
    films/
      _template/              what `./film new` copies
      aeon/                   the first film: scenes, the six prediction chains, the music plan, the music, the log
    shorts/
      _template/              what `./film new-short` copies (working 9:16 Quick Hits short spec)
    samples/                CC0 sound samples (Kenney), shared by every film
    fonts/                  open-licensed fonts, shared by every film
    tools/
      measure_audio.py        numbers for judging foley and spectral balance without hearing it
      ingest_essay.py         extracts and classifies graphs, memes, and figures from Substack/HTML/MD/PDF
      song_map.py             dynamic beat, downbeat, and word-time mapper for tempo-drifting tracks
      music_bed.py            stem beds with gated vocals and beat-matched ending splices
      check_video.py          cut jump-backs, 30-on-24 fps stutter, speech tail cutoffs, and 9:16 safe zones
      build_review_page.py    HTML triage sheet (Base / Keep / Maybe / Cut + favorite-part notes + Chrome/Safari fullscreen)
    docs/                   craft, process, short-form rules, music/Suno guide, AI clip QA, and gotchas

A film's folder holds its scene code, its `music/` (in git) and its `PRODUCTION_LOG.md`. Its `out/` and `stills/`
are rebuilt from the code and are not in git.

## How a film is put together

1. **Scenes.** A scene is a class with a `build()` method. It lays out a timeline of captions and silent beats, then
   pins things to it: a page slides in, a hand writes, a stamp lands, the camera moves. Everything that would make a
   sound logs an event as it is scheduled.
2. **Render.** Each scene is drawn frame by frame at 1920x1080, 30 fps, and piped straight into its own H.264 file,
   with its event log beside it.
3. **Foley.** The event logs of all scenes, in running order, become one sound-effects track.
4. **Music.** If the film has a music plan, the tracks are laid under the foley by scene and by cue.
5. **Master.** The scene files are joined without re-encoding and the sound is added. Then the file is decoded end to
   end and its loudness measured.

Because sound and music are built from the logs, changing a sound or the music never needs a re-render, and
changing one scene only needs that scene rendered again.

## When the toolkit is not enough

- **A new prop or a new sound.** Build it in the film's own folder first. Move it into `props.py` or `foley.py` when
  a second film wants it.
- **A world that is not a desk.** The engine does not know about desks. Write a module beside `desk.py` that
  subclasses `engine.Scene` and supplies `camera`, `light` and `draw`.
- **Any change to `essayfilm/`.** Run `./film aeon fingerprint` first and `./film aeon fingerprint --check` after.
  It hashes sample frames and the event log of every scene, so you know whether the change moved a pixel of a film
  that is already published.

## Requirements

Python 3 with numpy, scipy, Pillow, opencv-python-headless and fonttools, and ffmpeg with libx264. The first film was
built with Python 3.13, numpy 2.5, scipy 1.18, Pillow 12.3, OpenCV 5.0 and ffmpeg 6.1 on two cores and 7 GB of RAM.
A frame takes 40 to 100 ms on one core.

## Licences of what is bundled

- Toolkit and scene code: MIT. See [`LICENSE`](LICENSE).
- `samples/`: Kenney sound packs, CC0. See `samples/LICENSE.txt`.
- `fonts/`: open licences (SIL OFL, Apache 2.0, GUST, Bitstream Vera). `fonts/LICENSES.md` lists each one.
- `films/aeon/music/`: Dave's own tracks, made with Suno. They belong to that film.
