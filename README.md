# aeon-film

A video essay of Dave Goldblatt's "What to Expect From Aeon" (Quick Hits, 28 Nov 2026), drawn entirely in Python.
Everything happens on one desk seen from above: machine output arrives printed and gets a green stamp, human
understanding is pencil and red marker drawn stroke by stroke, and the predictions are dominoes.

This repo is also the starting point for turning other essays into films. The engine is reusable; the scene
files are one worked example.

## Layout

| Path | What it is |
| --- | --- |
| `src/engine.py` | Sprites, camera, baked desk plate, light map, captions, HUD, encoder pipe |
| `src/lib.py` | Desk scene base: sliding paper, handwriting, strokes, stamps, camera keys, day light |
| `src/props.py` | Procedural props: papers, phone, cards, tickets, stamps, tools, dominoes |
| `src/scenes_a.py`, `scenes_b.py` | The essay's scenes (opening through the pipeline, then Tier 0 to the end) |
| `src/chains_data.py`, `scenes_c.py` | The six prediction chains: text, then the scene builder and vignettes |
| `src/sound.py` | Foley from the picture's event log: recorded CC0 samples plus synthesized friction beds |
| `src/music.py` | Lays music stems under the foley, section by section |
| `src/render.py` | `sheet`, `still`, `dur`, `events`, `order`, `render` commands |
| `samples/` | Kenney CC0 sound packs, converted to 48 kHz mono WAV (see `samples/LICENSE.txt`) |
| `fonts/` | Open-licensed fonts the film uses (OFL, GUST, Bitstream Vera licence) |
| `PRODUCTION_LOG.md` | Who decided what, what was read, bugs, what nobody has checked |

Not in the repo: `out/` (renders), `stills/`, `work/`, and `music/` (the Suno tracks and stems; put them back
in `music/` as `Uneasy_Silence.wav`, `A_Quiet_Morning.wav` and a `Curious_Forward_Motion/` stems folder).

## Build

    pip install -r requirements.txt        # plus ffmpeg on PATH
    cd src
    python render.py dur                   # scene lengths, warns on 3-line captions
    python render.py sheet c1 12           # contact sheet of one scene into stills/
    python render.py render s01 s02 ...    # one mp4 + one event log per scene into out/
    ./assemble.sh                          # event logs -> foley -> music -> concat -> mux -> checks

Rendering is about 40 to 100 ms a frame on one core. Run two `render` processes side by side.

## Making the next one

1. Read `PRODUCTION_LOG.md` first, then the `code-film-production` skill.
2. Keep `engine.py`, `lib.py`, `props.py`, `sound.py`, `render.py`. Write new scene files.
3. A scene is a class with `build()`: schedule captions with `cap()`, drop things with `mv()`, write with
   `write()` and `stroke()`, stamp with `stamp()`, move the camera with `key()`. Everything that makes a sound
   logs an event, and the sound is built from that log.
4. Review contact sheets before every full render.

## Known gaps

- Nobody has watched a full render at speed inside this workspace, and the sound was designed without hearing it.
- Plates mirror at their borders: keep props inside a scene's `rect`.
- Captions are split automatically only in the chain scenes (`pieces()` in `scenes_c.py`).
