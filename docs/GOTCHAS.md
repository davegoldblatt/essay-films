# Gotchas, tips and tricks

Everything here happened on `films/aeon`, on later explainers, or across 200+ short-form cuts. When you hit a new one,
add it. Keep each entry to what went wrong, why, and what to do.

## Picture

**Cloning `Aeon`'s desk world onto an essay with different nouns.** `essayfilm/desk.py` (walnut wood, oval tungsten
lamp vignette, top-corner `JBMono` HUD) and `essayfilm/props.py` (rubber stamps, yellow Post-its, legal pads, floating
red Sharpie) were built for `films/aeon` because *Aeon* was about manuscripts dumped onto a table. Subclassing `Desk`
across all 10 variants of a new film makes every cut look like `Aeon` DLC even if `surface` changes, because `Desk`
bakes the same lamp cone, vignette, HUD, and subtitle strip onto every frame. Build new worlds directly on
`engine.Scene` from the new essay's own nouns; `./film <film> variants --audit` warns whenever >3 variants subclass
`Desk`, reuse `Aeon` stationery, leave text in the default subtitle strip, or share narrow frame brightness.

**Props mirrored at the edge of the frame.** A scene draws its desk once into a plate that covers `rect`. Outside
`rect` the plate mirrors. Anything placed or seen beyond it shows up reflected at the frame edge. Make `rect` cover
everything the camera will ever see, with margin. A plate costs width x height x 3 bytes, twice.

**Bake what has landed.** `mv(..., bake=True)` paints a sprite into the plate when it stops moving, and after that it
costs nothing per frame. Anything left live is drawn on every frame. In Aeon's second scene 722 sheets of paper
land on the desk, and it renders at normal speed because each one is baked the moment it lands.

**Start a scene from the last one's ending.** Scenes join with hard cuts. To carry objects across a cut, build them
in one helper and bake them at `t = -1` in the next scene (see `Open` in `films/aeon/scenes_a.py`).

**The lamp clips pale paper to flat white.** Check a full-size still of any scene with white paper near the lamp.
Tint the paper or lower `lamp_gain`.

**Captions run to two lines, never three.** `./film <film> dur` lists any that wrap to three. Split them by hand, or
call `capx()` and let the engine split at the clause nearest the middle. Emphasis is `*like this*`.

**The light dims under a caption by itself.** Do not add a bar or a box behind caption text.

**Text collides with things.** A marker scrawl crossed two chart labels on Aeon and nobody saw it on the contact
sheet. Sheets catch layout. Only full-size stills catch text.

**Small text disappears.** Keep on-screen text at 27 px or more at 1080p, and key lines at 35 to 50 px, after zoom.

**Missing glyphs.** A character a font lacks (a symbol such as ≠ in a handwriting face) is drawn from DejaVu instead
of failing in `text()`, and it looks different. Worse, `rich()` (which draws running captions in `Newsreader`) calls
Pillow directly without `text()`'s fallback, so characters missing from `Newsreader` (such as Hungarian `ő` in `Erdős`)
render as a missing-glyph rectangle unless synthesized or pre-composited into `_cap_cache` (`essayfilm.editorial`
provides `draw_text`, `hungarian_cap_sprite`, and 2x-supersampled geometric symbols `vec_neq`, `vec_check`, `vec_cross`).
Check a full still whenever a caption or prop uses an unusual character.

**Optical strikethroughs vs. PIL em-box coordinates.** `ImageDraw.text((x, y_top), ...)` anchors `y_top` at the top of
the font's invisible ascender/diacritic headroom, so hardcoding `y_top + 0.68 * size` lands near the baseline on faces
like `Newsreader`. Always compute the lowercase optical midpoint from `font.getbbox('x')` (`essayfilm.editorial.xheight_y`
and `strike_rect`), and center full-screen title lines using `font.getbbox('H')` (`cap_center_y`).

**Animated GIFs freeze on frame 0 if opened statically (and GIF89a `10 ms` centisecond delays beat against `30 fps`).**
Dragging a `.gif` into a chat window often rasterizes frame 0 into a static `.jpg`, and calling `PIL.Image.open(path)`
directly without `ImageSequence` freezes frame 0 on every video frame. Furthermore, GIF89a stores frame delays in
integer `10 ms` centiseconds, so a true `30 fps` (`33.33 ms`) GIF encodes delays as `30, 30, 40 ms`—which phase-beats
against `i / 30.0` timestamps and duplicates every fifth frame unless de-quantized back to `1 / 30 s`. Always render
animated `.gif`/`.webp` assets via `essayfilm.editorial.paste_gif` / `GifClip` (which automatically de-quantizes
30-fps centisecond jitter); `./film <film> audit` warns if an animated asset in `assets/` is loaded statically.

**Three-channel separation in editorial/diptych films (no internal monologue).** When prose lives on screen in a
dedicated typographic column (`essayfilm.editorial.DiptychScene`), keep the three channels orthogonal: (1) naked group
title slides (`"AI can't write software."`, zero `"VERSE II"` or topic badges), (2) pure cumulative essay verse on the
left page, and (3) silent contrapuntal visual diagrams on the right stage with an unmarked footnote rule below (no
`"SOURCE:"` pill, no parroted essay sentences inside the graphic, and no `"built entirely in code"` meta-slogans).
`./film <film> audit` flags administrative debris and verbatim prose duplication inside `paint_visual`.

**Apostrophes in captions (and `./film new` titles).** `'Nvidia's moat'` is a syntax error, and `./film new slug "The
Skeptic's Prayer"` substitutes the title into single quotes in `film.py`. Write captions and `TITLE` in double quotes. A
scene file that does not import renders nothing, and the old mp4 stays where it was. A master was built from one that
way. See "Stale renders" below.

**Randomness must come from a stable seed.** Python's `hash()` changes from process to process, so two render
workers would draw two different films. Seed from `zlib.crc32` of a name, as `engine.crc` does.

**Frames are meant to be drawn in order.** `write()` remembers where the pen last was so it can lift away from that
spot. A frame fetched out of order just after a line of handwriting ends can show the pen leaving from a slightly
different place. Renders go in order, so films are fine. Do not be surprised by a `still` at such a moment.

**A scene that is not in `film.py` is not in the film.** `scenes()` is the running order and the only one. Aeon's
`S12` is the old 55-second version of the predictions: still in the file, not in the list.

**The readout top right.** Set `gauge_label` and `gauge` on the film's `Base` class. Override `gauge_at(t)` in a
scene to make the number move or turn green. Leave `gauge_label` empty for no readout.

**Orient a cold viewer before zooming in.** Showing one isolated row of a table or procedure first reads as random
words. Show the whole sheet or screen briefly so the viewer knows what it is, then highlight or zoom into the single
item that matters.

**First cuts run twice too fast for a cold viewer.** Twice on explainers and repeatedly on shorts, a cut that passed
every per-caption formula still lost a viewer seeing the material cold. Budget about 3 words per second across
*everything* the viewer has to read in the shot (cards, UI labels, quotes, and captions combined), plus 1 second to
find the text. On vertical shorts, opening titles need at least 0.28 seconds per word (2.2 seconds or more for 7 to
8 words).

**Nothing new during a camera move.** End a caption before a pan, zoom or scroll starts, and hold about 1 second
after it settles before bringing in the next caption or highlight.

**Bridge between visual registers.** Hard-cutting from a dark title card straight into a bright white document or UI
screen feels harsh. Use a brief bridge card or clear the text and crossfade into the next register while settling
from a 4% zoom over about a second.

**Draw UI redraws at 4x and measure fallback font widths.** Drawing screen mockups at 4x resolution keeps text crisp
through a 2x camera push, and static UI states can be cached once. Open fonts (`Inter`, `DejaVu`) run wider than OS
defaults (`Segoe UI`, `SF Pro`), so check string widths against container boxes before rendering. Keep `drift = 0`
on pointer lines and highlight boxes so outlines never wiggle.

**Zoom in 1:1 where animated layers meet.** A flashing border crossed the letters of a status chip for 0.8 seconds
and looked like a clean edge on a 360 px contact sheet. Whenever an animated bar, highlight or badge moves near text,
inspect full-size crops across the transition at 6 to 8 frames per second.

**Caption linger bleeds one frame across a cut.** If captions linger 0.30 seconds after their nominal end time,
setting the end time to `cut - 0.30` and rounding to two decimals can leave the caption visible on the first frame of
the next shot. End captions at least 0.36 seconds before a shot boundary and check the first frame after every cut.

**Contact sheets miss motion faults.** Single-frame grids never show a jump-back at a cut, a beat bounce that misses
the beat, or a frame-rate stutter. Before rendering a batch with a new transition or camera move, inspect 4 frames
before and 4 frames after each cut, run `python tools/check_video.py cuts`, and watch a 3-piece pilot at speed.

**Same-scene cuts jump backward if crops reset.** Putting a held still (with a slow push-in) right before a moving
clip of the same scene from its initial crop makes the framing snap backward at the cut. Two consecutive shots of the
same scene must either be continuous (hold frame 0 of the clip itself and continue the exact crop window forward) or
make a deliberate cut at least 15% tighter or wider without rewinding clip time.

**Fast snap zooms step without enough sub-frames.** A 4-frame snap zoom drawn with 5 motion-blur sub-windows looked
like discrete steps. Averaging 12 intermediate windows along the zoom path makes the 4-frame move smooth.

**Match render frame rate to source clips.** Most generated video clips run at 24 fps. Rendering them in a 30 fps
timeline duplicates every fifth frame and produces a visible stutter that contact sheets miss. Note that `ffmpeg`'s
`mpdecimate` filter falsely flags smooth slow-motion clips as duplicates; check true stutter by looking for near-zero
(`< 0.15`) grayscale frame-to-frame deltas (`python tools/check_video.py motion`).

## Text

**The words are the author's.** Captions are the essay's sentences, trimmed. Keep a list in the production log of
every word on screen that is not from the essay.

**Essays disagree with themselves.** Aeon's body and appendix give different odds and dates for most of the same
predictions. The film uses the body. Pick one, log it, tell the author.

**PDF extraction drops things at page breaks.** One of Aeon's 34 appendix headings fell on a page break and was not
extracted. Count the items against the original before building from extracted text.

**Dave's writing rules apply to anything in his voice**, captions included: no em dashes, no "not X but Y" setups,
no stacked abstract nouns, varied sentence length. The tool is at github.com/davegoldblatt/ramsay.

## Sound

**An agent cannot hear.** Say so. Everything about the sound is then a measurement or a guess, and a person has to
listen before it is called done.

**Synthesized impacts sound harsh, twice over.** Version 1 was sine-based and read as "boop beep": one tone stood 11
to 14 dB over its neighbours and rang for 100 to 140 ms. Version 2 was modal synthesis tuned against bright reference
clips (keyboards, mouse clicks) and was still harsh. Recorded foley fixed it. Real desk impacts carry almost nothing
above 1 to 2 kHz, stand 5 to 10 dB over their neighbours, and fall 20 dB in 8 to 31 ms. Start from a sample in
`samples/`. Synthesize only long friction (writing, sliding) and keep it dark.

**Measure the reference first.** `python tools/measure_audio.py samples/ impact_wood_medium,book_place` prints what
real takes measure. Tune a new sound to those numbers, then ask a person.

**A window can hide the thing you are measuring.** The first measurement pass put a Hann window over each short
clip, which zeroed the attack and made every sound look duller than it was. The tool uses 5 ms tapers.

**A sound name the foley does not know is silent.** `foley.build` prints a warning with the names. The vocabulary
is at the top of `essayfilm/foley.py`.

**The foley bus is normalized to its loudest hit.** In a short film with a few quiet events, those events come out
loud. Check the loudness line that `assemble` prints, and listen.

**Twenty-four minutes of audio is a lot of memory.** One stereo float32 track of that length is about 550 MB. A
single FFT convolution over it was killed for memory on a 7 GB box. The foley uses overlap-add convolution, float32
and in-place maths. Keep it that way when adding stages.

**A pipe hid that failure.** The old build script ran `python sound.py | tail -1`, the shell reported `tail`'s
success, and a master was built with the previous cut's 9-minute sound under a 24-minute picture. `./film assemble`
now runs each stage on its own and stops on the first failure. In any script of your own: `set -e -o pipefail`.

**Music files must be 48 kHz, 16-bit WAV.** `mix.rd` refuses anything else and prints the ffmpeg line to convert
it. A 44.1 kHz file read as 48 kHz plays fast and sharp, and nothing else would tell you.

**Stems are not all the same length.** Suno stems of one track differed by two samples. `mix.stems` trims to the
shortest. Do the same in your own plan before adding arrays.

**One track under a long section wears out.** Aeon's predictions run 16 minutes over a 100-second loop. What helps:
leave the drums stem out, crossfade the seam, and switch arrangement by section (every stem for the main beats, keys
and synth alone for the quieter ones).

**Levels on Aeon**, set by meter: music at -10.5 dB under the opening, -8 dB under the predictions, -7.5 dB under
the coda, then +3 dB and a limiter on the whole mix. Result: -22.3 LUFS integrated, -1.4 dBFS true peak. Short-form
feed videos target louder masters (-14.0 LUFS integrated, -1.0 dBTP true peak).

**Speech timestamps stop before the word finishes.** Speech-to-text word end times (`faster-whisper`) routinely land
80 to 120 ms before trailing consonants (`"las---"`). Cutting a voice shot at the model's timestamp clips the word.
Step 20 ms RMS windows after the last word and cut at least 0.15 seconds after speech energy drops to floor
(`python tools/check_video.py audio`). To slow a voice clip, hold a frame inside a natural silence gap between
sentences rather than trimming near words.

**Feed `faster-whisper` raw float32 samples, and mind `vad_filter`.** Container metadata quirks can crash `av` when
`faster-whisper` opens a file path directly; decode to 16 kHz mono `float32` via `ffmpeg -nostdin` and pass the numpy
array. On instrumental music with no vocals, `vad_filter=False` hallucinates `"Thanks for watching!"`, so check
vocal-free beds with `vad_filter=True` (expecting empty output). Conversely, `vad_filter=True` can miss sung hooks
inside a dense mix, so locate sung lines on the solo track or vocals stem with `vad_filter=False`.

**Unmastered stems do not sum to the mastered song.** Summing Suno's non-vocal stems and peak-limiting to -1 dBTP
produced a -20 LUFS bed because raw stems carry high transients. Verify alignment against the full mix by
cross-correlation (`lag == 0`, not sample-by-sample subtraction), scale by least-squares gain, and apply loudness
normalization plus a true-peak limiter (`tools/music_bed.py`). Start and end gated vocal windows inside measured
50 ms silence gaps on the vocal stem so adjacent words never bleed in.

**Quarter-second fades sound like mistakes on shorts.** Ending a 20-second video with a 0.25 to 0.4 second fade right
after a lyric sounds abrupt and unfinished. Either generate tracks built for the target duration with a written final
hit, or splice beat-to-beat (`beat N` to `beat N`, 10 to 15 ms crossfade) onto the song's real ending chord and let
it decay naturally (`tools/music_bed.py`).

## Rendering and assembling

**Stale renders.** If a scene fails to render, its old mp4 is still there, and the master will happily use it. This
happened once. Guards now in place: a render removes its record before it starts and writes it only on success;
`assemble` stops if a scene's mp4 has a different frame count from the scene as coded, and lists scenes rendered
before the latest code edit. Read that note. When unsure, render the scene again.

**Never re-encode the picture to change the sound.** One mp4 per scene, joined with ffmpeg's concat demuxer and
`-c copy`, sound added with `-c:v copy`. A new mix takes a few minutes. A changed scene costs that scene's render.

**Rebuild sound without rendering.** `./film <film> events` rewrites the event logs from the code. If only sound
events, levels or the music plan changed, `assemble` is all you need. If any timing changed, render that scene.

**Use every core.** `render --jobs N` splits scenes across N processes, longest first. One process uses one core.
Aeon's first cut (16,120 frames) took about 8 minutes on two cores.

**The first run on a fresh clone is slow to start.** It builds the desk's wood texture into `work/` (about 50 MB)
before anything draws.

**Long jobs outlive a tool call.** Agents: start a full render or `assemble` with `nohup ... &`, write to a log,
and poll it. Never `pkill -f` a pattern that also matches your own command line.

**ffmpeg's loudness filter prints a line every 100 ms.** Grepping its output for "I:" once returned megabytes. Read
only the summary at the end, as `./film check` does.

**Paths with spaces.** Suno names stems `0 Lead Vocals.wav`. Quote paths, and in shell loops use
`find -print0 | while read -d ''`.

**Changing `essayfilm/`.** `./film aeon fingerprint` before, `./film aeon fingerprint --check` after. Name a few
scenes to make it quick. The hashes are only comparable on the same machine with the same library versions.

**`ffmpeg` reads `stdin` in loops.** Running `ffmpeg` inside `while read name; do ...; done < list.txt` without
`-nostdin` or `stdin=subprocess.DEVNULL` lets `ffmpeg` swallow bytes from `list.txt` as interactive commands,
corrupting filenames and halting mid-batch. Always pass `-nostdin` and `stdin=subprocess.DEVNULL`.

**Shell chains ending in `&` background the whole chain.** `cd dir && export X=1 && python run.py &` runs the whole
subshell in the background and leaves subsequent commands in the old directory without `X`. Put `cd` and `export` on
their own lines before `nohup ... &`.

**Generator faults multiply by batch size.** Two subtle generator bugs once forced 142 shorts through two full
re-renders (84+ minutes each). Whenever introducing a new format, cut rule, or effect, render 3 pilot drafts first
and have a human watch and listen before running the batch. Render memory-heavy scripts one process at a time when
close to RAM limits; a silent OOM kill often shows up only as a truncated-frame line from `ffmpeg`.

**Never lower bitrate just to fit a chat upload limit.** Dropping bitrate to squeeze under a 25 MiB transfer cap
visibly degrades feed uploads and forces re-renders. Keep masters at full bitrate (10+ Mbps for 1080x1920 shorts)
and either send a separate preview copy or chunk/stage the full file.

## Delivering and publishing

**Big files.** In a Claude chat session a 301 MiB file went through and a 472 MiB one was refused. The 747 MB master
was sent as three gzipped byte chunks with a SHA-256, reassembled locally, and the hash compared. A 720p copy is the
quick way to let someone watch.

**A browser agent cannot upload the video.** Its file-upload tool stops at a few megabytes. Dave drags the file
into YouTube Studio, then the agent fills in the rest.

**YouTube Studio defaults.** Check the category and the language after the form loads. The category came up as
Sports once.

**Chapters.** `out/timeline.json` has each scene's start time in seconds.

**Leave the tabs open.** When queueing a video, a post and a tweet for review, do not close the tabs afterwards.
He looks at them in his own browser.

**Ask before anything goes public.** Queue it, show it, wait for "publish".

**Lead with what is in the film.** The first tweet draft opened with how the film was made. His reply: why are your
internal thoughts the interesting part? Open with the content: the scenes, the predictions, the odds. How it was made
is one clause, last, if at all.

**Do not put your own hedges in his voice.** A draft post called the film "rough in places". He had called it
"really good". Caveats about the work go in the production log and in your report to him, never in copy that goes
out under his name.

**Do not explain in social post copy which frames are real vs synthetic.** Sorting frames into real and generated
inside a post caption reads like a legal disclaimer and makes readers doubt the whole piece. Put visual provenance
labels discreetly on the frame itself when needed and use the platform's native AI toggle rather than apologizing in
caption prose.

**Platform upload traps on vertical shorts.** Instagram's web uploader defaults 9:16 videos to a 1:1 square crop and
chops off the title unless switched to 9:16 before the caption step. Meta's Business Suite reel composer checks both
Facebook and Instagram by default. First-time API Reel publishers can return `published` via Graph while remaining
hidden from logged-out viewers until app live-mode and business checks clear; always verify a new API path with an
unauthenticated fetch. Never download a watermarked file from one platform to upload to another.

**Test HTML review pages in both Chromium and WebKit.** Browser native fullscreen video captures arrow-key events
differently across Chrome and Safari. Build review sheets with a custom fullscreen overlay (`tools/build_review_page.py`)
and verify keyboard navigation in both engines. Give re-rendered review files a fresh filename so file-sync caches
never serve a stale copy.
