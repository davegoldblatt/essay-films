# ON THE TABLE: production log

A video essay of Dave Goldblatt's "What to Expect From Aeon" (Quick Hits, 28 Nov 2026), made entirely in code.

## Who decided what
- Dave: the essay, every claim, every number, every quote. He asked for a video essay "in code", told me to read first, and pointed at a reference he likes ("The Last Boring Slide").
- Claude: the direction, the cut-down of the text, the design, the code, the sound. Nobody has watched the full film at speed or heard the sound. I reviewed stills and contact sheets only.

## Capabilities checked (first ten minutes)
- 2 CPU cores, 7 GB RAM, no GPU. Python 3.13, Pillow, numpy, OpenCV, ffmpeg 6.1.
- No image or video model. No text-to-speech. Everything is drawn procedurally.
- I cannot hear. Sound is designed blind from the picture's event log and measured (EBU R128). A human listening pass is an open item.
- Fonts: Anton, Latin Modern (installed); Newsreader, JetBrains Mono, Permanent Marker, Caveat, Gochi Hand, Special Elite (npm @fontsource, all open licenses).

## What I read before choosing a direction
- William Thurston, "On Proof and Progress in Mathematics" (1994). Mathematicians produce understanding; a table of answers is the wrong product. The fuss over the computer proof of the four-color theorem was people asking why.
- Ted Chiang, "Catching Crumbs from the Table" (Nature, 2000). Human scientists become interpreters of machine science.
- Tony Zhou and Taylor Ramos, "Postmortem: Every Frame a Painting" (2017). An essay is an argument; put each point on a flash card and rearrange until the line is tight; point at the specific thing on screen.
- Phillip Lopate's criteria for the essay film (via UCLA Film & Television Archive's summary): it speaks in words, one voice, a personal point of view. Words can be written on screen.
- Adam Curtis, "It Felt Like a Kiss" (2009), as described by IDFA and the IDA: no voice-over, a few blocks of text.
- David Kaiser, "Drawing Theories Apart" (MIT page): Feynman diagrams spread through teaching and daily hand work until they were second nature.
- Kezuroukai planing meets (Fine Woodworking, Popular Woodworking): shavings measured by micrometer, single-digit microns.
- Quisquater et al., "How to Explain Zero-Knowledge Protocols to Your Children": you learn that she knows the word and nothing else.
- The reference artifact's source: one physical metaphor per idea, a formal conceit that carries the theme (the selection box), plain copy, a callback ending.

## Direction: everything happens on one table
The essay's own nouns are a desk: papers "dumped onto the table", "pen and paper", "domino chains", hand planes.
- Two registers. Machine output arrives printed, complete, stamped green. Human understanding is pencil and red marker, drawn stroke by stroke. (Dave's own header image is a red marker scrawl over a clean chart.)
- The stamp is verification. The pencil is understanding. Each has one sound.
- The voice is Dave's sentences as captions. No narrator: there is no TTS here and I could not check one by ear.
- The predictions are six dominoes seen from above. Standing, you see only the edge. Fallen, you can read the face.
- Light runs from a desk lamp at night to morning blinds to lamp-off.

## Rejected
- A ride down the perplexity curve as terrain: too close to the reference's exponential ride.
- A transit map where the express skips the UNDERSTAND stop: clean, but cold, and nothing to do with pen and paper.
- Synthetic narration: unverifiable by me; can be added later as an audio-only remux.
- Outside quotes (von Neumann, Feynman's blackboard): they fit, but the words on screen should all be Dave's.

## Notes on the text
- Captions are Dave's sentences, trimmed. Quotes from Maynard, Moshkovitz and the nine-year-old are as printed in the essay.
- The essay body and its appendix give different odds and dates for most calls (body is usually 5 points higher). The film uses the body's "My Call" figures. Flagged to Dave.
- No em dashes anywhere (his rule).

## Bugs and versions
(see end of file)


## Build notes (added after the render)

- Engine: `src/engine.py` (sprites, camera, baked plate, light map, captions), `src/lib.py` (desk scene base, tools, stamps),
  `src/props.py`, `src/scenes_a.py` (S01 to S07), `src/scenes_b.py` (S09 to S16), `src/sound.py`, `src/render.py`.
- 15 scenes, 16,120 frames, 537.4 s at 1920x1080, 30 fps. One encoded file per scene, joined with the concat demuxer, sound added with `-c:v copy`.
- Render time: about 8 minutes on two cores (40 to 100 ms per frame).
- Sound: 309 foley events read from the same event log the picture used, plus a room tone. No music. Measured, not heard:
  -23.3 LUFS integrated, -2.4 dBFS true peak, loudness range 21 LU.

## Text decisions

- Captions are the essay's sentences. Long ones are split across two or three captions. The two parenthetical dashes in the
  "Every modern institution" sentence became commas. "(55%)" style odds are read as "55%."
- The six big dominoes use the body "My Call" odds. The appendix lists different odds for several of the same calls
  (Agade 40% and mid-2028, P vs NP 30%, FFI 40%, superconductor 25%, CUDA 50%, short-seller 60%). Flag to Dave.
- The 34 small dominoes carry short labels I wrote from the appendix headings, with no odds on them. Item 33 is labelled
  "FLAGSHIP SHELVED" by inference: its heading fell on a PDF page break and was not extracted.
- Prop text that is mine, not the essay's: Dana's pad notes, the ASTRA label tapes, ticket subtitles, "THEOREM" on the slide,
  "see you in 2029", "obvious.", the WAIT / GO / DEPLOYED / SHELVED stamps, the phone lock screen (time 11:47 is invented).
- The chart is redrawn from the essay's image by eye. Point positions are approximate.

## Bugs found and fixed

- Plate borders reflect: props placed outside a scene's plate showed up mirrored at the frame edge (S07 tickets, S16 sticky). Fixed by widening the plates.
- Captions that wrapped to three lines (S04). Split.
- Lamp clipped pale paper to flat white. Lowered the lamp.
- Marker scrawl on the chart collided with labels twice. Moved it under the curve and dropped the GPT-4.5 label.
- Sound: an off-by-one in the scratch envelope crashed the first build.

## Not done

- Nobody has watched the film at speed. I reviewed contact sheets and stills only.
- Nobody has heard the sound.
- No narration. No TTS engine was available.

## Revision 2 (after Dave watched v1, 28 Nov evening)

Dave's notes: (1) sounds are "boop beep" and harsh; (2) the predictions get no time and they are the crux. No limit on length.

### Sound v2 (src/sound.py; v1 kept as src/sound_v1.py)
- Measured v1 against real recordings (ESC-50 clips: door knock, mouse click, keyboard, footsteps, clock tick, brushing) with work/ameasure.py.
  v1 impacts had one sine tone standing 11 to 14 dB over its neighbours and rang 100 to 140 ms; real knocks and clicks measure 5 to 10 dB and 8 to 31 ms.
  v1 scratches put 46 to 61% of their energy in 2 to 5 kHz. The whole v1 mix was 84% below 250 Hz.
- v2: modal impacts (many damped modes, contact pulse, energy-normalised mix), friction scratches driven by stroke speed,
  jittered impulse trains for phone/printer/scanner, one synthetic small room, 60 Hz high-pass, soft knee, no limiter. -27.4 LUFS, -5.3 dBFS peak.
- First measurement pass was wrong: a Hann window over each clip zeroed the attack. Switched to 5 ms tapers.
- Still unheard by me. Test file sent: Aeon_sound_v2_test_720p.mp4.

### Predictions act v2 (src/chains_data.py + src/scenes_c.py replace S12)
- Six chain scenes c1..c6, then the 34-domino appendix wave (s12b).
- Each chain: hero domino (the call) -> workspace with a bespoke vignette and "then" slips while Dave's sentences run as captions
  -> one mid-size domino per further prediction with a small evidence card, slips and captions.
- Odds and dates on the dominoes are the essay BODY figures.
- Order of scenes: s01 s02 s03 s04 s05 s06 s07 s09 s10 c1 c2 c3 c4 c5 c6 s12b s13 s14 s15 s16.

### Repo
- Dave wants a private repo. gh token in this workspace is invalid; no repo exists yet. Need him to create an empty private repo, then add_repo with push.
- Repo needs: fonts (19 TTFs in /home/claude/aeon/fonts + system Anton, Latin Modern, DejaVu), relative paths, README, requirements.

### Revision 2, as built
- Sound v3: Dave still found v2 harsh, so every impact is now a recorded CC0 sample (Kenney Impact, Interface and RPG packs,
  in samples/). Measuring them showed why v2 failed: real foley impacts carry almost nothing above 1 to 2 kHz, and I had tuned v2
  against bright ESC-50 clips (keyboard, mouse click). Only long scratches, the phone buzz and the printer are still synthesized, darkened.
- Music: Dave's three Suno tracks. "Uneasy Silence" under the first two acts and under Tier 0 and the premise; "Curious Forward
  Motion" looped under the predictions, drums stem left out, full arrangement for each chain's call and keys plus synth only for
  the follow-on dominoes; "A Quiet Morning" under the coda. Final mix -22.3 LUFS, -1.4 dBFS true peak.
- Predictions act: 55 s became 15 min 40 s. 6 hero calls with vignettes, 16 follow-on dominoes with evidence cards, 110 captions.
- Bug: sound.py was killed for memory on the 24-minute timeline and assemble.sh did not notice (pipe hid the exit code), so the
  first v2 master carried the old 9-minute foley. Fixed with overlap-add convolution, float32, a tiled room tone, and pipefail.
- Film is now 23:59. Nobody has watched v2 at speed or heard it.

## Revision 3: the repo becomes a toolkit (28 Nov, late)

Dave's notes: frame the repo around making other essay films, put the music in git, and write down the gotchas.

- Paths in the entries above are the old ones. `src/engine.py`, `src/lib.py`, `src/props.py`, `src/sound.py`,
  `src/music.py` and `src/render.py` are now `essayfilm/engine.py`, `desk.py`, `props.py`, `foley.py`, `mix.py` and
  `cli.py`. The scene files, `chains_data.py` and this log moved to `films/aeon/`. `src/assemble.sh` became
  `./film aeon assemble`. `sound_v1.py` and `sound_v2.py` are in `films/aeon/history/`.
- Moved out of the engine and into this film: the LOG-PERPLEXITY readout (now a generic gauge, set in `base.py`)
  and the music plan (`score.py`). Moved from this film into the engine: the caption splitter (`Scene.capx`).
- New: `./film` with `new`, `render --jobs`, `assemble`, `check`, `fingerprint`; a template film; guards against
  assembling from a stale scene; `tools/measure_audio.py` (the script behind the sound measurements above).
- Checked, not assumed: 120 sample frames and all 20 event logs hash the same before and after the move. The foley
  bus, the music bus and the final mix are bit-identical. The master assembled from the new layout has the same
  SHA-256 as the published one (70a7a970...9c291b).
- The template film was scaffolded with `./film new`, rendered on two workers and assembled. One still from its
  encoded master was looked at. Nobody has watched or heard it.
- Music is now in git under `films/aeon/music/` (17 WAVs, 378 MB).
- Still true: nobody in this workspace has watched Aeon at speed or heard it.

