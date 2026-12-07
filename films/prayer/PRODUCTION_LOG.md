# THE AI SKEPTIC'S PRAYER: production log

Essay Film #2 in `essay-films`, built from Dave Goldblatt's Substack essay **"The AI Skeptic's Prayer"** (`https://davesquickhits.substack.com/p/the-ai-skeptics-prayer`, published 20 Nov 2026, 541 words / 52 body sentences across 6 escalating stanzas + 2-line coda). Tracked on personal Linear under `DAV-508` (*Essay Films & Quick Hits Video*).

## 0. Who decided what & capabilities checked

- **Dave:**
  - The essay (`52` body sentences verbatim) and writing rules (zero em/en dashes, zero "not X, but Y" setups).
  - Stage 1 critique (v1 variants cloned `Aeon`'s tabletop kit) and winning Stage 1 base pick: **`V04 - KINETIC POSTER` ("render in full V04 - KINETIC POSTER")**.
  - Stage 2 v2 director revisions after watching v1:
    1. Give each stanza's group statement (`"AI can't do math."`, etc.) standalone full-slide emphasis.
    2. Replace bureaucratic `"STANDARD"` labels.
    3. Add verified bibliographic study / article / publication / month-year / URL citations at the bottom of each empirical beat.
    4. Embed both actual Will Smith spaghetti memes in `S03`.
    5. Replace the generic `"archived post"` at `~4:00` (`S06` Beat 9) with exact verbatim quotes, names, outlets, and dates (Gary Marcus, *Nautilus*, Mar 10, 2022; Yann LeCun, `@ylecun` on X, Sep 13, 2023).
    6. Remove `"Made entirely in code. Every word is the essay's exact text."` from the closing credits.
  - Stage 2 v3 diptych redesign & toolkit directives after watching v2:
    1. Remove `"VERSE 1"` / `"VERSE II"` everywhere and remove `"SOURCE"` badges at the bottom.
    2. Make title slides completely naked—only `"AI can't write software."` (and the other 5 group statements) centered on black.
    3. Separate prose from visualizations in a left/right diptych: pure cumulative essay verse on the left page, pure non-redundant visualizations on the right stage, zero agent internal monologue.
    4. Make both Will Smith spaghetti `.gif`s actually animate (`assets/will_smith_2023.gif` at 287 frames / 30 fps and `assets/will_smith_2025.gif` at 355 frames / 30 fps, copied directly from Desktop rather than chat-flattened `.jpg`s).
    5. Fix the red strikethrough lines at `~4:05` (`S06` Beat 9) so they bisect lowercase optical x-height cleanly instead of sitting near the baseline.
    6. Study film/book composition essays before rebuilding, and extract extensible repo abstractions into `essayfilm/`.
  - Stage 2 v4 polish notes after watching v3:
    1. Open the film on `"The AI Skeptic’s Prayer / by Dave Goldblatt"` (`0:00..3.55s` of `S01`) before `"AI can’t do math."`
    2. Replace the unclear `S03` Beat 7 red-border EKG graphic with a self-explanatory Blind Audience Screening comparison on an identical clip (`84%` moved when label hidden -> `31%` when `"Made by AI"` is shown, `Bellaiche et al., Cognitive Research, Jul 2023`) and clarify Beat 8 (`Disclosed: 100% AI-Generated` 5/5 stars -> `[ FILM ✓ -> VIEWER X ]`).
    3. Replace the unclear `S06` Beat 8 blank-boxes eraser graphic with a `@skeptic` Post History search (`query: "AI will never"`) deleting 4 dated posts (`Mar 2021..Oct 2024`) to `[ Post deleted ]` / `0 posts found` right before Beat 9 pulls up the cached Marcus & LeCun quotes; also clarify Beat 7 (`+$ Net Profit | 0% Can Do Job | 100% Jobs Taken`).
    4. Remove the abrupt mid-bar music cutoff at `4:13`: carry `Curious_Forward_Motion` continuously across bar-locked downbeats (`cfm.map.json`) all the way into the track's real written closing progression and resolving final chord in `S07`.
- **Agent (Antigravity):** primary-source research (8 topic sources + 7 film/typographic composition texts), repo-wide anti-`Aeon`-cloning checks, new shared `essayfilm/editorial.py` + `essayfilm/craft.py` static taste compiler, Stage 1 10-world tournament (`V01..V10`), Stage 2 v3 `V04` diptych build (`s01..s07`, `4:34.0`), 6-stem *Boléro* score + spatialized CC0 foley, and 3 companion 9:16 vertical pilot shorts (`shorts/prayer_01..03`, `21.80s` each at `-14.0 LUFS`).
- **Capabilities & assets:** Apple M2 Pro (12 cores, 32 GB RAM, `ffmpeg 8.0.1`). Real multi-frame animated GIFs staged from Desktop into `films/prayer/assets/will_smith_2023.gif` (`365x360`, 287 frames, `9.56s`) and `films/prayer/assets/will_smith_2025.gif` (`374x374`, 355 frames, `11.83s`), both rendered at 30 fps via `essayfilm.editorial.GifClip`.
- **Blind/deaf agent constraint:** Every visual check was performed via scene contact sheets, 1:1 1080p/1920p stills, and safe-zone overlays (`read_file`); every audio check was performed via EBU R128 loudness, spectral balance, decay envelopes, and cut/motion frame-delta checks (`tools/measure_audio.py`, `tools/check_video.py`).

---

## 1. Topic reading (8 primary sources read before coding)

1. **Imre Lakatos, *Proofs and Refutations* (1976) & *The Methodology of Scientific Research Programmes* (1978):** Hard core (`"AI can't"`) vs. *protective belt* of ad hoc auxiliary clauses, *monster-barring* (`"those are puzzles"`), and *exception-barring* (`"only Phoenix"`).
2. **Karl Popper, *The Logic of Scientific Discovery* (1934/1959):** *Conventionalist / immunizing stratagems* rescue a claim from falsification only by shrinking its empirical territory toward zero (`"a blizzard on Neptune"`).
3. **Quintilian, *Institutio Oratoria* (Book III.6) & Dayna Craig, *"The Narcissist's Prayer"* (2015):** Classical four-step forensic *status* retreat (*coniectura* -> *definitio* -> *qualitas* -> *translatio*).
4. **Maurice Ravel, *Boléro* (1928):** Unchanging rhythmic ostinato escalating purely through additive orchestration across 6 stages before an abrupt stop.
5. **Pamela McCorduck, *Machines Who Think* (1979) & Larry Tesler's Theorem:** The *AI Effect* ("AI is whatever hasn't been done yet").
6. **William Thurston, *"On Proof and Progress in Mathematics"* (*Bulletin of the AMS*, Apr 1994):** Formal verification vs. human comprehension—and how undefined `"understanding"` becomes an unfalsifiable bar.
7. **Henri Bergson, *Laughter* (*Le Rire*, 1900):** *"Something mechanical encrusted upon the living"* (the *jack-in-the-box* and *snowball* comic mechanisms).
8. **Josef Müller-Brockmann, *Grid Systems in Graphic Design* (1981), Saul Bass, Harun Farocki (*Schnittstelle*, 1995), & Chris Marker (*Letter from Siberia*, 1958):** Bold constructivist scale hierarchy, side-by-side comparison inside one frame, and re-reading the opening claim under a revisionist frame at the end.

### v3 Composition & Split-Screen Reading (7 primary texts studied before v3 diptych rebuild)
1. **Harun Farocki, *"Cross Influence / Soft Montage"* (2002) & *Schnittstelle* (*Interface*, 1995):** Co-presence of two panes replaces sequential hard-cut bludgeoning; relationship emerges silently across the hairline divide.
2. **Scott McCloud, *Understanding Comics* (1993, Ch. 6 "Show and Tell"):** Banishes *duo-specific* redundancy (repeating prose words inside the graphic) in favor of *interdependent* panels where prose carries the rhetorical retreat and the right stage supplies silent visual proof.
3. **Edward Tufte, *Visual Explanations* (1997) & *Beautiful Evidence* (2006):** Strips all "administrative debris" (`VERSE I`, `SOURCE:`, `SHIFT #NN`, chrome headers) and keeps text-evidence comparison "within the eye-span".
4. **John Berger, *Ways of Seeing* (1972):** Stamping editorial thesis slogans over an image patronizes the viewer and kills visual tension.
5. **Robert Bringhurst, *The Elements of Typographic Style* (Ch. 2 & Ch. 8) & Jan Tschichold, *The Form of the Book*:** Anaphoric verse belongs flush-left, ragged-right on a dedicated typographic page (`x = 84..796`, ~45-58 chars), building down the page so the litany's geometry is physically visible.
6. **Walter Murch, *In the Blink of an Eye* (1995):** Staggering visual entry (`0.08-0.14s`) against prose appearance prevents split-screen attention whiplash.
7. **Extensible Abstractions Extracted into `essayfilm/`:** Promoted `essayfilm/editorial.py` (`FontMetrics`, `xheight_y`, `cap_center_y`, `strike_rect`, `GifClip`, `paste_gif`, `EditorialTheme`, `DiptychScene`, `SAFE_STAGE_9X16`) and 3 new static audits in `essayfilm/craft.py` (`audit_animated_assets`, `audit_editorial_debris`, `audit_diptych_redundancy`).

---

## 2. Ten escalating-variance audition cuts (`./film prayer variants`)

Stage 1 explored 10 zero-`Aeon` `engine.Scene` worlds (`REVIEW-variants-v2.html`, `board-v2.jpg`):
- **V01 (var 1/10):** `LITURGICAL BOOK` — rag-cotton letterpress catechism with stair-step rightward indents.
- **V02 (var 2/10):** `BENCHMARK CHART` — FT/Economist chart where `97.0%` scares the `50%` finish line into `>100%` overflow.
- **V03 (var 3/10):** `SPLIT SCOREBOARD` — 50/50 split isolating immutable `271` Firefox facts from a cycling excuse stack.
- **V04 (var 4/10):** `KINETIC POSTER` — Saul Bass bone/jet-black/vermilion/emerald geometric poster blocks (**WINNER**).
- **V05 (var 5/10):** `TERMINAL & PR BLAME` — GitHub-dark Linux boot log vs. auto-spawned `@skeptic` PR review comments.
- **V06 (var 6/10):** `VERNIER RATCHET` — gunmetal Vernier gauge ratcheting its jaw rightward on a pawl click before contact.
- **V07 (var 7/10):** `DISPATCH RADAR` — 15-city radar + Neptune inset zooming to a 1-block sneak-walk footsteps trail.
- **V08 (var 8/10):** `RIGGED FLOWCHART` — state machine routing all 4 branches to `[DOESN'T COUNT]` -> `[YOU'RE WELCOME]`.
- **V09 (var 9/10):** `IPO TERMINAL` — `$33B` + IPO curve with a red magnifier loupe on a `-1.8%` Riemann dip + live quote rewrite.
- **V10 (var 10/10):** `BLACK VOID GUTTER` — black void, tiny telemetry, and a `1.65s` silent gutter hold before `"So really, / you're welcome."`

---

## 3. Synthesis: Dave's base pick (`V04`) + favorite parts harvested

- **Winning base spine:** **`V04 - KINETIC POSTER`** (selected by Dave). Owns the entire film's 4-ink screenprint palette (`BONE #F4F1E8`, `JET #0E0E10`, `VERM #E03C26`, `EMER #12806A`), standalone full-bleed `JET` chapter slides (`VERSE I`..`VERSE VI`), flat geometric block collisions, diegetic poster typography (`Anton`, `lmsans10-bold`, `JBMono-Bold`, `Newsreader`), and bottom `[SOURCE]` bibliographic strips.
- **Favorite parts harvested from the 9 runners-up (`[grafted]` vs `[held back]`):**
  - **From `V02` & `V06` `[grafted]`:** Ratcheting vermilion threshold bar (`THE BAR` / `SHIFT #01..#44`) in `S01` and `1.96% -> 97.0%` `SWE-bench` overflow chart in `S02`.
  - **From `V03` `[grafted]`:** 50/50 alabaster-vs-jet split scoreboard in `S02` (`271` Firefox holes / Project Glasswing on left vs. self-striking excuse cards on right).
  - **From `V07`, `V08`, & `V09` `[grafted]`:** 15-city Waymo grid + Neptune blizzard + 1-block sneak-walk footsteps (`S04`); pre-wired double-bind forks (`S05`); ascending Anthropic Nasdaq IPO wedge + circular Riemann-day dip loupe + dated verbatim quote cards (`S06`).
  - **From `V10` `[grafted]`:** Hard cut to pure `JET` black void + `1.65s` musical silence hold before `"So really, / you’re welcome."` (`S07`).
  - **From `V01` & `V05` `[held back]`:** Held back `V01`'s antiqued serif book borders and `V05`'s macOS window chrome.

---

## 4. Music score & bespoke Suno v6 prompts (`V04 - KINETIC POSTER`)

- **Score (`score.py`, v4 continuous bar-locked build):** 6-stage additive stem crescendo (`Curious_Forward_Motion` stems scaled by `0.8494`: `Keyboard` in `S01` -> `+Synth` `S02` -> `+Bass` `S03` -> `+Guitar` `S04` -> `+Percussion` `S05` -> `+Drums` `S06`), spliced strictly on exact bar-1 downbeats (`cfm.map.json`) with zero mid-scene dropouts, gently easing `Drums` (`-4.5 dB`) entering `S07` while transitioning seamlessly into the song's real written closing progression and resolving final chord (`bars[42]..99.85s`) under the closing title slate.
- **Suno v6 prompts (Suno v6 `Advanced` mode; leave `Lyrics` empty for instrumentals):**
  - **16:9 Master Ostinato:** `108 BPM mid-century Saul Bass crime-jazz meets chamber minimalist ostinato, dry brushed snare and crisp woodblock clockwork pulse from beat 1, walking pizzicato upright bass, staccato vibraphone and dry Rhodes in warm 250Hz to 1200Hz midrange, Ravel Bolero style gradual additive build adding muted trumpet, baritone sax, and cello spiccato every 8 bars, tight dry 1960s studio room, witty deadpan tension, sudden hard band stop on beat 1 with natural room decay, zero reverb wash, no vocals`
  - **9:16 Vertical Shorts Riff:** `108 BPM tight Saul Bass jazz-funk instrumental riff from beat 1, punchy dry snare and clavinet plus muted brass hook in 300Hz to 1500Hz phone speaker midrange, upright bass pocket, adding one horn layer every two bars, one-beat full silence drop right before a crisp written final big-band chord hit on beat 1 with sub-1s tail, zero slow intro, zero fadeout`

---

## 5. Prop text & unmarked bibliographic citations (v3 silent visual stage)

- **Zero editorial badges:** All `"VERSE I..VI"`, `"SOURCE"`, `"SHIFT #NN"`, and `"built entirely in code"` strings removed. Each stanza opens on a naked black card showing only the essay's exact opening sentence (`"AI can't write software."`, etc.).
- **Right-stage numerical/data tokens & unmarked footnote citations:**
  - **S01:** `2 + 2 = 4`, `42`, `10`, `ERDŐS`, `Re(s) = 1/2`, `17,000,000 LINES`, `Lean 4 • Mathlib`, `0 sorries`, `HOL Light`, `Isabelle`, `Metamath`, `?`, `[           ]`; citations: Cobbe et al. *GSM8K* (`arxiv.org/abs/2110.14168`, Oct 2021); Wei et al. *Chain-of-Thought* (`arxiv.org/abs/2201.11903`, Jan 2022); Sebastien Bubeck & Thomas Bloom (`erdosproblems.com`, Oct 2025); Levent Alpöge & Claude (Anthropic, Nov 20, 2026); Lean FRO & Mathlib (`lean-lang.org`, Nov 20, 2026); Harrison / Nipkow / Megill; Mirzadeh et al. *GSM-Symbolic* (`arxiv.org/abs/2410.05229`, Oct 2024); William Thurston (*Bulletin of the AMS*, Apr 1994).
  - **S02:** `def solve(x): return ok(x)`, `SWE-bench (%)`, `2.0%`, `50%`, `97.0%`, `>100%`, `???`, `49th ICPC World Finals • 12 / 12`, `A..L`, `PROD DB`, `0`, `Linux 6.9 • 100,000 LoC`, `*16-bit boot: gcc fallback`, `Firefox 150 Security Advisory`, `271`, `Claude Mythos`, `0 Prior Audits`, `1999`, `27 YEARS`, `2026`; citations: Chen et al. *HumanEval* (Jul 2021); Jimenez et al. *SWE-bench* (Oct 2023 -> 2026, `swebench.com`); 49th ICPC World Finals Baku (Sep 2025, `icpc.global`); Jason Lemkin & Amjad Masad (*Fortune*, Jul 2025); Nicholas Carlini (Anthropic, Feb 2026); Mozilla & Anthropic *Project Glasswing* (Apr 2026, `mozilla.org`).
  - **S03:** `will_smith_2023.gif` (`2023`), `will_smith_2025.gif` (`0.0 dB`), `00:08`, `110:00`, `94%`, `0 bpm`, `Blind Audience Screening • Identical Film Clip`, `84% Moved / Label Hidden`, `MADE BY AI / 31% "AI" Label Shown`, `Disclosed Label: 100% AI-Generated / Viewer Rating: ★★★★★`, `FILM`, `VIEWER`; citations: ModelScope (`u/chaindrop`, Reddit `r/StableDiffusion`, Mar 2023); Brooks et al. OpenAI Sora (Feb 2024, `openai.com/sora`); Google DeepMind Veo 3 (May 2025, `deepmind.google`); Higgsfield AI (*Seedance 2.5*) *"The Cully Hill Boys"* (NYC, Aug 2026, `higgsfield.ai`); Bellaiche et al. *"Humans versus AI"* (*Cognitive Research*, Jul 2023).
  - **S04:** `PHX` + 14 U.S. city codes (`SF..MCO`), `500,000 / wk`, `-214 C`; citations: Waymo One Phoenix (Oct 2020) & 15-city `500,000` weekly rides (`waymo.com`, 2026).
  - **S05:** `=`, `Adaptyv Bio`, `Twist Bioscience`, `Kd < 2 nM`, `0 Pre-2026`, `14/15 2026 Targets Bound`, `HUMAN + AI`, `?`, `AI SOLO`, `!`; citations: Bender, Gebru et al. (ACM FAccT, Mar 2021); Anthropic Autonomous Protein Binders (Aug & Oct 2026, `anthropic.com`); Gottweis et al. (Feb 2025); Lu et al. (Aug 2024).
  - **S06 & S07:** `100M users`, `$0`, `2023 $20/mo`, `2024 $20/mo`, `2025-26 Enterprise`, `$33B`, `NET`, `Anthropic Nasdaq IPO • $1.5T`, `-1.8% (Nov 20)`, `+$ Net Profit`, `0% Can Do Job`, `100% Jobs Taken`, `Post History • query: "AI will never"`, `@skeptic • Mar 2021..Oct 2024`, `[ Post deleted ]`, `0 posts found`, `17M`, `97%`, `110m`, `500K`, `14/15`, `$33B`; **Verbatim dated quotes (`S06` Beat 9, struck at optical x-height):** Gary Marcus (*Nautilus*, March 10, 2022: `“Deep learning is hitting a wall.”`, `nautil.us/deep-learning-is-hitting-a-wall-238440`) and Yann LeCun (`@ylecun` on X, September 13, 2023: `“Auto-Regressive LLMs can’t plan (and can’t really reason).”`, `x.com/ylecun`); opening & closing cards (`The AI Skeptic’s Prayer`, `by Dave Goldblatt` / `Dave Goldblatt`, `davesquickhits.substack.com`).

---

## 6. Open items (weaknesses & what nobody has watched or heard)

- **Unwatched v3 diptych render at 30 fps:** All v3 changes (naked title pages, left cumulative prose / right silent visualization diptych, 30-fps animated Will Smith GIFs, and `getbbox('x')` optical strikethroughs at `~4:05`) were verified via contact sheets, 1:1 1080p stills, unit tests, and `check_video.py` frame-delta analysis—not yet watched end-to-end by human eyes at 30 fps. On the two longest stanzas (`S02` at 10 lines and `S06` at 11 lines), left-column prose drops to `29 px` (`Newsreader`), which reads crisply on 1080p desktop/TV screens (`prayer-v3.mp4`) though smaller on a phone in landscape.
- **Unheard v3 mix by human ears:** The `4:34.0` master (`-22.2 LUFS`, `-1.5 dBTP`) and three `21.8s` vertical shorts (`-14.0 LUFS`) lock the *Boléro* cutoff dynamically to `tl.cue('s06', 'music_stop')` and the acoustic coda to `tl.cue('s07', 'lamp_off')`; verified by meter (`measure_audio.py`, `check_video.py audio`), not yet heard by human ears.
