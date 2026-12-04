# essay-films: notes for agents

This repo turns Dave Goldblatt's essays into films drawn entirely in Python. `essayfilm/` is the shared toolkit.
Each film is a folder under `films/`. `films/aeon` is the first one and the worked example.

Read `docs/CRAFT.md` and `docs/GOTCHAS.md` before you start a film, cut a short, or touch the toolkit. Read
`docs/MAKING_A_FILM.md` for long-form 16:9 essay films, `docs/SHORT_FORM.md` for 9:16 vertical cuts and trailers,
`docs/MUSIC_AND_SUNO.md` for beat-mapped scores and stem beds, and `docs/AI_MEDIA.md` whenever a piece mixes in
generated stills or clips.

## Commands

    ./film                                  # lists every command
    ./film list
    ./film new <name> "Title"               # copies films/_template (with PRODUCTION_LOG.md)
    ./film <film> ingest <url_or_file>      # extracts embedded graphs, memes, and figures -> films/<film>/assets/
    ./film new-short <name> "Question?"     # copies shorts/_template (9:16 vertical short)
    ./film short <spec.json> [--stills|--audit]  # audits and renders a 9:16 vertical short (-14 LUFS)
    ./film <film> dur                       # scene lengths; flags captions that wrap to three lines
    ./film <film> audit                     # static craft, plate-margin, eye-trace, pacing, and log checks
    ./film <film> sheet <scene> [n] [t0 t1] # contact sheet -> films/<film>/stills/
    ./film <film> still <scene> <t> ...     # full-size frames
    ./film <film> render [scene ...] [--jobs N]
    ./film <film> assemble                  # foley + music + join + mux + checks -> films/<film>/out/<film>.mp4
    ./film <film> fingerprint [--check] [scene ...]

    # Standalone audio, beat-mapping, and blind-agent video QA helpers:
    python tools/measure_audio.py <wav_or_dir>
    python tools/song_map.py --audio <wav> --bpm 104 --out <map.json>
    python tools/music_bed.py stem-bed --stems <dir> --full <wav> --map <map.json> --out <bed.wav>
    python tools/check_video.py cuts|motion|audio|safezone <mp4_or_png>
    python tools/build_review_page.py <mp4 ...> --out work/REVIEW-v1.html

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

    essayfilm/   engine.py (drawing), desk.py (the desk world), props.py, foley.py, mix.py, craft.py, shorts.py, cli.py
    films/<film>/film.py        title, scene order, music plan
    films/<film>/base.py        what every scene of the film shares
    films/<film>/music/         tracks and stems, 48 kHz 16-bit WAV, in git
    films/<film>/out/, stills/  rebuilt from code, not in git
    shorts/<name>/short.json    9:16 vertical short spec (scenes, stills, clips, spotlight cards, beat maps)
    samples/, fonts/            shared, open-licensed
    work/                       scratch and caches, not in git

## Checking your work

- `./film _template render && ./film _template assemble` exercises the whole pipeline in about a minute.
- `python -m unittest tools/test_tools.py` runs the unit tests for beat tracking, stem beds, and video/audio QA checks.
- On vertical or clip-based batches, render 3 pilot drafts first, run `tools/check_video.py` (`cuts`, `motion`, `audio`),
  and have Dave watch and listen before rendering the batch.
- `./film aeon assemble` from existing scene renders must reproduce the published master: 43,158 frames, 23:58.6,
  -22.3 LUFS, -1.4 dBFS true peak.
- When you hit a new gotcha, add it to `docs/GOTCHAS.md` in the same change.
