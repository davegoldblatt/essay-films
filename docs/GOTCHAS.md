# Gotchas, tips and tricks

Everything here happened on the first film (`films/aeon`) or is a habit that paid off there. When you hit a new one,
add it. Keep each entry to what went wrong, why, and what to do.

## Picture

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
of failing. It works, and it looks different. Check a still whenever a caption or prop uses an unusual character.

**Apostrophes in captions.** `'Nvidia's moat'` is a syntax error. Write captions in double quotes. A scene file that
does not import renders nothing, and the old mp4 stays where it was. A master was built from one that way. See
"Stale renders" below.

**Randomness must come from a stable seed.** Python's `hash()` changes from process to process, so two render
workers would draw two different films. Seed from `zlib.crc32` of a name, as `engine.crc` does.

**Frames are meant to be drawn in order.** `write()` remembers where the pen last was so it can lift away from that
spot. A frame fetched out of order just after a line of handwriting ends can show the pen leaving from a slightly
different place. Renders go in order, so films are fine. Do not be surprised by a `still` at such a moment.

**A scene that is not in `film.py` is not in the film.** `scenes()` is the running order and the only one. Aeon's
`S12` is the old 55-second version of the predictions: still in the file, not in the list.

**The readout top right.** Set `gauge_label` and `gauge` on the film's `Base` class. Override `gauge_at(t)` in a
scene to make the number move or turn green. Leave `gauge_label` empty for no readout.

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
the coda, then +3 dB and a limiter on the whole mix. Result: -22.3 LUFS integrated, -1.4 dBFS true peak.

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
