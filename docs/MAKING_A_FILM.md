# Making an essay film

The process that produced the first film, in the order that worked. `films/aeon/PRODUCTION_LOG.md` is the record of
one run through it. Read [CRAFT.md](CRAFT.md) for visual rhetoric, pacing, motion, and sound-picture relay, and
[GOTCHAS.md](GOTCHAS.md) for the mechanical traps that went wrong before.

## 0. Know what you are working with

Ten minutes, before any design:

- Cores, RAM, Python, ffmpeg, fonts. The first film was made on 2 cores and 7 GB.
- What is missing. On that box: no GPU, no image or video model, no text-to-speech.
- If an agent is doing the work, it cannot hear. Say so on day one, design the sound by measurement, and put a human
  listening pass on the list of open items.
- Start `PRODUCTION_LOG.md` in the film's folder now. Who decided what, what was read, what was rejected and why,
  bugs, and what nobody has watched or heard.

## 1. Read, ingest, and run the 10-variant tournament

Read [CRAFT.md](CRAFT.md) first, then read the essay twice. Read around it: 5 to 8 primary books, papers, or essays it
argues with or touches on. Log what you read and what you took from each in `PRODUCTION_LOG.md`.

Run `./film <name> ingest <essay_url_or_file>` to pull every embedded graph, meme, and screenshot into
`films/<name>/assets/` so real visual receipts are staged (`P.figure_sheet`, `P.meme_card`) or measured directly rather
than guessed from memory. List the essay's own concrete nouns. The Aeon essay talks about papers "dumped onto the
table", "pen and paper", "domino chains" and hand planes, so the film happens on a desk.

Before building 15 or 20 full scenes, run the two-stage **10-variant tournament**:

1. **Make 10 increasingly high-variance audition cuts (`films/<name>/variants.py`).** Do not default to `Desk`
   (`essayfilm/desk.py`), walnut wood, tungsten lamp cones, rubber stamps, or Post-its: those belonged to `Aeon`'s
   nouns. Pick the essay's crux beat and write `V01` through `V10` (~8 to 20 seconds each) mainly directly on
   `engine.Scene`, climbing strictly from `variance = 1` (clean editorial print, data chart, split scoreboard) through
   kinetic poster type, terminals, mechanical instruments, vector maps, state diagrams, and formal wildcards
   (`variance = 10`). Give every variant a `pitch` and a `stealable` one-liner. `./film <name> variants --audit` flags
   `Desk`/stationery overuse, identical subtitle chrome, and flat brightness spread automatically.
2. **Inspect, render, and stop for Dave:**
   ```bash
   ./film <name> variants --audit
   ./film <name> variants --sheets      # inspect stills/variants/board.jpg first
   ./film <name> variants --jobs 4      # renders v01..v10 with foley + out/variants/REVIEW-variants.html
   ```
   Hand `out/variants/REVIEW-variants.html` to Dave and stop. He picks the winning base variant (and marks any favorite
   parts to keep).
3. **Synthesize favorite parts into one coherent physical grammar.** Review all 9 runners-up, pick the 2 to 4 sharpest
   standalone mechanics (a sound switch, a camera pullout, a HUD counter, a silent gutter hold) that strengthen Dave's
   chosen base without mixing conflicting surfaces, log the synthesis map in `PRODUCTION_LOG.md`, and expand that
   hybrid across the full film. In `films/aeon`, one physical conceit carries the whole film:
   - Machine output arrives printed, complete, and gets a green stamp.
   - Human understanding is pencil and red marker, drawn stroke by stroke.
   - The predictions are dominoes. Standing, you see the edge. Fallen, you can read the face.

Write down the directions and parts you held back and why. The next film will be tempted by the same ones.

## 2. Cut the text

- The captions are the author's sentences, trimmed. No narrator, no paraphrase, no outside quotes.
- Ask the author what the crux is before you budget time. The first cut of Aeon gave the six predictions 55 seconds
  out of nine minutes. The author's note after watching: the predictions are the crux. They now run 15 minutes 40 seconds.
- If the essay disagrees with itself (Aeon's body and appendix give different odds for the same calls), pick one
  source, say which in the log, and tell the author.
- Anything on screen that is not the essay's words (a label on a prop, a note on a pad, a time on a phone) goes in
  the log under "prop text that is mine".

## 3. Lay out the film

    ./film new my_essay "The Essay's Title"

- `film.py`: the title, the scene order, and later the music plan.
- `base.py`: what every scene shares, such as the readout top right.
- One idea per scene. Give each scene a short `name` (it becomes a file name) and a `slug` (the label top left).
- Put repeated structures in a table. Aeon's six chains and their 16 follow-on dominoes are one data file
  (`chains_data.py`) and one scene builder (`scenes_c.py`). Nobody built 22 scenes by hand.

## 4. Build a scene

Read `films/_template/scenes.py` once. The order inside `build()` that keeps scenes easy to change:

1. **What is already on the desk**: `bake(-1, sprite, x, y, rot)`.
2. **The timeline**: `cap(key, text)` for a caption, `hold(key, seconds)` for a silent beat. Both advance a clock and
   return the moment they start. A caption stays up for `max(2.2, 0.65 + words / 3.2)` seconds unless you pass `dur`.
3. **What happens**, pinned to those moments: `mv` (slide or drop), `write` (handwriting), `stroke` (a drawn line or
   circle), `stamp`, or your own function appended to `self.live`.
4. **The camera** last: `key(time, centre_x, centre_y, zoom)`.

Units: one desk unit is one pixel at zoom 1, and (0, 0) is the middle of the desk. A sprite's `s` is its pixel
density, so `s=1.5` survives a 1.5x zoom without going soft.

Sound comes for free: `mv`, `write`, `stroke` and `stamp` log their own events. Add others with
`snd(time, name)`. The names are listed at the top of `essayfilm/foley.py`.

**Live data plots (`essayfilm/plots.py` & `P.plot_card`):** Drive curves, area wedges, bar series, and scatter plots
from exact numeric values or CSVs (`series_from_csv`) rather than eyeballed pixels. On non-`Desk` worlds
(`editorial.DiptychScene`, posters, or `9:16` shorts inside `SAFE_STAGE_9X16`), render `plots.DataPlot` directly onto
the frame (`plot.render(im, series, progress=u)`) and anchor loupes or callouts with `plot.data_xy(x, y)` /
`plot.uv(u, v)`. On `Desk` worlds, `P.plot_card(...)` mounts the same `DataPlot` onto a sprite exposing
`card.data_xy(x, y)`, `card.uv(u, v)`, and `card.stroke_points(pts, ox, oy, rot)` for live `s.stroke()` curves.

## 5. Look before you render

    ./film my_essay dur                  # lengths; warns about captions that run to three lines
    ./film my_essay sheet s03            # 12 frames across the scene
    ./film my_essay sheet s03 9 12 20    # 9 frames between 12 s and 20 s
    ./film my_essay still s03 14.2       # one frame, full size

Contact sheets catch layout and timing. Full-size stills catch text: collisions, clipped highlights, a caption over
a prop. Look at every scene's sheet before the first full render, and again after any change.

## 6. Render and assemble

    ./film my_essay render --jobs 2      # every scene; or name the ones that changed
    ./film my_essay assemble

`assemble` refuses to build from a scene whose length no longer matches its render, and notes scenes rendered before
the latest code edit. It ends with a strict decode, the length, and the loudness.

## 7. Sound

- Use the vocabulary in `foley.py`. For a new sound, start from a recorded sample in `samples/`, not from synthesis.
- Measure before and after with `tools/measure_audio.py`. Its header says what real foley measures.
- Music is a plan in `film.py`: which track under which scenes, at what level, fading where. `films/aeon/score.py`
  shows looping, a second pass from a different start point, and switching arrangements with stems.
- Put tracks in the film's `music/` folder as 48 kHz 16-bit WAV. They are tracked in git.
- Levels are set by meter when nobody can listen. Say so in the log and ask for a listening pass.

## 8. Deliver

- The master is `films/<name>/out/<name>.mp4`: H.264, 1080p30, AAC, faststart.
- `out/timeline.json` has every scene's start time. That is the chapter list.
- A file too big to hand over in one piece: gzip it in byte chunks, send the SHA-256, reassemble, compare.
- Before calling it done, put the weaknesses first: what nobody has watched at speed, what nobody has heard, what was
  set by meter. A clean decode is not a claim about quality.

## 9. After the author watches

Expect a second pass. On Aeon it changed three things: the sound (synthesized, then recorded), the time given to the
predictions, and music where there had been none. Log the notes and what changed, in the film's production log.
