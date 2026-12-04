# Music, Suno, stems, and beat-synced cuts

How to compose, prompt, measure, stem-mix, and splice music for both 20-second vertical shorts and long-form essay
films when an agent cannot hear the audio directly.

## 1. Composition rules for short-form phone scores

Long 3-minute songs make poor beds for 20-second videos: their energy builds too late and cutting them off with a
quarter-second fade sounds abrupt. Short pieces work best with music written for a 20-second phone speaker slot.

| Principle | Source | Practical rule for a 15 to 25 s cut |
| --- | --- | --- |
| Write for the playback room | David Byrne (*How Music Works*) | Phone speakers roll off sharply below ~200 Hz. Put the hook in the midrange: guitar, brass, snare, claps, keys. |
| Hit "the one" | James Brown & Bootsy Collins | Anchor cuts on beat 1 of each bar. At 104 BPM, one 4-beat bar is `2.31 s`, ideal for one readable visual shot. |
| Catch the ear in bar 1 | Berry Gordy, George Martin, Nile Rodgers | Start the riff and drums on beat 1. Zero count-in, zero slow pad fade-in. |
| Melody first, words last | Max Martin + YouTube Shorts retention data | Sung words in second 1 read as a jingle/ad. Play the melody instrumentally under the body, and bring vocals in only near the payoff or end card. |
| Leave space in the mix | Prince, Rick Rubin, Quincy Jones | At most 3 active elements at once (drums + riff + 1 layer). Until the end card, on-screen captions are the lead voice. |
| Build across steps | Nile Rodgers, Max Martin | Add one subtle layer per visual beat, then drop 1 beat of silence right before the closing hook or card. |
| Strong syllables on strong beats | Stephen Sondheim, Pat Pattison | Keep any sung hook to one short phrase with stressed syllables on downbeats, preceded by a brief rest so ASR and human ears catch the first consonant cleanly. |
| End on a written final hit | David Huron, Leonard Meyer, film editors | End on a decisive final chord/hit on beat 1 and let it decay naturally (`< 1 s` tail, below `-35 dB` at EOF). Never fade out mid-phrase. |

### Reference 9-bar grid (104 BPM, ~20.8 seconds)

| Bars | Time | Picture | Music arrangement |
| --- | --- | --- | --- |
| Bar 1 | `0.0 - 2.3 s` | Opening question / hook frame | Drums + midrange riff from beat 1 (no vocals) |
| Bar 2 | `2.3 - 4.6 s` | Orientation / subject close-up | Same two parts |
| Bars 3 - 5 | `4.6 - 11.5 s` | Core evidence / 3 steps | Add one supporting element per bar |
| Bars 6 - 7 | `11.5 - 16.2 s` | Payoff / synthesis screen | Full instrumental lift |
| Bars 8 - 9 | `16.2 - 20.8 s` | Closing card | 1-beat drop, optional short vocal hook, written final hit on bar 10 beat 1 |

Always measure the returned audio and cut the picture to the actual beat map rather than assuming the generator
followed the bar count.

## 2. Suno v6 prompting, downloads, and stems

- **UI modes (Suno v6):** Separate `Lyrics` and `Style` boxes live under **Advanced** (older guides call it Custom).
  Leaving `Lyrics` empty produces an instrumental (there is no separate Instrumental toggle).
- **Suno sings everything in `Lyrics`:** Put only structural tags (`[Intro]`, `[Break]`, `[End]`) and exact words to
  be sung in `Lyrics`. Put tempo, instruments, register, and mix notes strictly in `Style`.
- **Duration `Auto` is non-deterministic:** The exact same tags and one-line lyric produced 20 to 23 s takes in one
  session and 42 to 61 s takes in the next. Generate multiple takes (2+ per style), measure all of them, and record
  the exact UI settings that produced winning lengths.
- **Prompt BPM is only a hint, and tempo drifts:** Asking for `170 BPM` routinely yields `182 to 186 BPM`, and roughly
  a third of generated tracks speed up as they play. Never slice bars with fixed `60 / bpm` multiplication; map every
  beat from the audio (`tools/song_map.py`).
- **Mid-track hook placement:** Even when tags request a sung hook on the final two bars, Suno frequently places a
  single lyric around bar 5 (9 to 13 s) followed by 3 to 4 instrumental bars to a clean final hit. Measure word times
  before promising where vocals land.
- **MP3 vs WAV metadata:** Suno MP3 downloads embed the prompt lyrics and song UUID in ID3 tags; WAV downloads strip
  both. Convert working masters to `48 kHz` 16-bit WAV (`ffmpeg -nostdin -i in.mp3 -ar 48000 -c:a pcm_s16le out.wav`)
  for frame-accurate mixing, while noting the song ID in filenames (`funk-d687e591.wav`).
- **Stems:** Open the track's `...` menu -> `Get Stems` -> `Auto Split` (up to 12 stems). Note that first downloads
  and stem splits consume plan credits; re-downloads of already unlocked formats are free. There is no official public
  Suno API (third-party "Suno APIs" are ToS-violating cookie wrappers that risk commercial licensing rights).
- **Cold-viewer lyric check:** Read every sung word as someone who has seen *only* this cut. If a track sings a phrase
  referring to an unmentioned concept, replace the song or stem-mute the vocal; adding an explanatory caption will not
  fix viewer confusion.

## 3. Mapping beats, building stem beds, and splicing endings

### Dynamic beat and bar mapping (`tools/song_map.py`)

```bash
python tools/song_map.py --audio track.wav --bpm 104 --out track.map.json
# Better when stems are available:
python tools/song_map.py --drums "0 Drums.wav" --vocals "0 Lead Vocals.wav" --bpm 104 --out track.map.json
```

`song_map.py` computes a spectral-flux onset envelope, scans around `--bpm` (including half/double time), tracks tempo
drift beat-by-beat onto drum hits, estimates bar-1 downbeats from low-frequency kick energy, and (when `--vocals` or
`--words` is passed with `faster-whisper` installed) records word timestamps. When mapping a full mix without stems,
beats lock tightly to hits (~30 ms), while bar-1 phase should be cross-checked against the final hit or vocal entry.

### Stem beds and beat-matched endings (`tools/music_bed.py`)

When cutting a 20-second short from a 45 to 180 second track, avoid fadeouts with one of two clean patterns:

1. **Full stem bed with gated vocal window + real song ending:**
   Sums all non-vocal stems, opens the vocal stem only during `start-end` (verified to start and end in 50 ms vocal
   silence gaps), checks `lag == 0` cross-correlation against the full mastered song, scales by least-squares gain,
   jumps cleanly on matching beats (`end=T:E`) to the song's real final hit, and normalizes to `-14.0 LUFS`:
   ```bash
   python tools/music_bed.py stem-bed \
     --stems path/to/stems_dir \
     --full path/to/full_song.wav \
     --map path/to/full_song.map.json \
     --out out/short_bed.wav \
     --vocal-window 45.20-47.66:0.04 \
     --end 47.58:144.71
   ```
2. **Beat-matched splice of a stereo track (no stems needed):**
   Joins sections `[a0, b0)` + `[a1, b1)` on matching beats of the bar (e.g., beat 3 to beat 3) with an equal-power
   crossfade (10 to 15 ms) and writes an updated `.map.json` with shifted beat and bar timestamps:
   ```bash
   python tools/music_bed.py splice \
     --audio path/to/full_song.wav \
     --map path/to/full_song.map.json \
     --out out/short_cut.wav \
     --parts 17.20-37.60 54.10-58.40
   ```

Always have a human listen to any spliced join before publishing.
