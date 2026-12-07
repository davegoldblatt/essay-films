# Craft: visual rhetoric, pacing, motion, and sound

`GOTCHAS.md` and `SHORT_FORM.md` keep renders from breaking. This file is about why a piece holds a viewer's mind once
everything decodes cleanly.

When an agent directs a film or short in code without craft anchors, it falls into four predictable habits: literal
"see-say" slideshows (drawing an icon for every noun in the caption), flat pacing (every scene cut to the same beat
density), robotic keyframes (prop, camera, and caption starting and stopping on the exact same frame), and redundant
foley (putting a sound on every twitch). The rules below come from filmmakers, editors, animators, and information
designers who solved those exact problems, translated directly into how scenes and shorts are built here.

## 0. Reading, the 10-variant tournament, and favorite-parts synthesis

1. **Standing craft (this file).** Read once per session so visual staging, cuts, motion curves, and sound relays stay
   sharp.
2. **Topic-specific reading (before every new film or short series).** Before proposing a visual direction, read 5 to
   8 primary essays, histories, papers, or chapters around the specific subject of the piece (never generic blog
   roundups). Log each source and the single structural idea it gave in `PRODUCTION_LOG.md`.
3. **Stage 1: Render 10 increasingly high-variance audition cuts, then stop and show Dave (`./film <film> variants`).**
   Dave judges rendered motion in seconds; prose pitches on paper flatten formal differences, and uniformity is what
   makes machine output feel dead (John Ruskin, *"The Nature of Gothic"*). Instead of building a 15-minute film on your
   first guess, isolate the **single crux beat** of the essay and build **10 playable ~8 to 20 second versions
   (`V01` to `V10`)** in `films/<film>/variants.py` (or a 10-entry `variants.json` for 9:16 shorts), climbing strictly
   in variance:
   - **Do NOT clone `Aeon`'s desk world.** `Desk` (`essayfilm/desk.py`), its walnut wood + tungsten lamp vignette,
     rubber stamps, Post-its, legal pads, and floating red Sharpie (`props.py`) were invented for `films/aeon` because
     *that* essay was literally about papers dumped on a table. Build at least 7 to 10 of `V01..V10` directly on
     `engine.Scene` around *this* essay's own form and nouns (`./film <film> variants --audit` warns if >3 variants
     subclass `Desk`, reuse `Aeon` stationery, leave text in the identical subtitle strip, or share uniform brightness):
   - **`V01` to `V03` (low variance, clean canonical forms native to the essay):** Rag-paper editorial print / liturgical
     book layout with diegetic verses, clean FT/NYT data-journalism charts, or a crisp 50/50 split scoreboard.
   - **`V04` to `V06` (medium variance, kinetic, computational, and tactile shifts):** Full-bleed Saul Bass / Swiss
     kinetic typography (where words *are* the composition rather than subtitles), live dark-mode CI/terminal panes, or
     precision Dieter Rams mechanical gauges.
   - **`V07` to `V10` (high to extreme variance, alternate worlds and wildcards):** Vector radar/cartography, pre-wired
     state-machine flowcharts, financial/Bloomberg ticker timelines, inverted chronology, or a pure black-void theatre
     monologue with margin telemetry and a `1.5s` silent gutter hold before the turn.
   - Give every variant a `pitch` and a `stealable` one-liner naming its single sharpest standalone invention. Inspect
     `stills/variants/board.jpg` (`./film <film> variants --sheets`), render `./film <film> variants --jobs 4`, and
     **stop to show `out/variants/REVIEW-variants.html` to Dave** so he can pick the best one.
4. **Stage 2: Graft favorite parts from the runners-up onto the winning spine.**
   Once Dave picks his favorite variant `vK` (plus any parts he tagged in `REVIEW-variants.html`), go back through all
   9 remaining variants and **pick your favorite specific parts** across them: a darkness sound relay from `v05`, a
   running HUD counter from `v07`, a camera pullout from `v04`, or a 1.4-second silent hold before the turn from `v10`.
   - **Coherence rule:** `vK` owns the world, surface, and visual grammar. Graft **2 to 4 compatible inventions** that
     sharpen `vK`, and explicitly hold back incompatible surfaces or styles so the finished piece feels authored by one
     mind rather than stitched from ten committees. Log every grafted and held-back part in `PRODUCTION_LOG.md`.

---

## 1. Visual rhetoric: kill "see-say" wallpaper

- **Picture and words do two different jobs (Tony Zhou & Taylor Ramos, *Every Frame a Painting*; Sergei Eisenstein).**
  If a caption reads *"Every modern institution relies on verification"*, drawing four icons of buildings adds zero
  information. The image must either prove the sentence with a specific artifact, expose the mechanism underneath it,
  or sit in ironic tension against it.
- **Give the whole piece one physical grammar (Harun Farocki, *Schnittstelle / Interface*).** Farocki treated the
  worktable (*"I edit at my writing desk and I write at my editing table"*) as a place where two artifacts sit side by
  side so comparison happens inside the frame. Assign physical rules to conceptual categories and keep them strict
  from start to finish. In `films/aeon`, machine output arrives pre-printed and stamped green; human comprehension is
  drawn stroke by stroke in pencil and red marker; standing dominoes show only an edge until they fall and reveal
  their face.
- **Re-read an earlier object instead of inventing a tenth prop (Chris Marker, *Letter from Siberia*).** In Marker's
  Yakutsk sequence, playing the exact same street shot three times under three framings proves that context builds
  meaning. Bringing an opening note, chart, or prop back in the final act after the viewer understands its stakes
  hits harder than introducing fresh scenery.
- **The index-card spine and pointing first (Zhou & Ramos).** Put each beat of the argument on one card and reorder
  until the spine reads cleanly from start to finish without throat-clearing. Inside a shot, **point the viewer's eye
  at the exact spot on screen first** (a camera push, a dim surround, a marker circle, a pause), and let the caption
  arrive half a beat later to name what they are already looking at. Cut out of a scene as soon as the turn lands;
  never append a summary sentence explaining what the audience just watched.

---

## 2. Dramatic propulsion: tension before exposition

- **Exposition only inside active tension (Alexander Mackendrick, *On Film-Making*).** Mackendrick's first law:
  *"Exposition is boring unless it is in the context of some present dramatic tension or crisis."* Never open an essay
  film or a 20-second short with definitions, taxonomy, or throat-clearing setup. Open on the anomaly, collision, or
  puzzling artifact (`aeon` opens in the dark on a nine-year-old's crayon note; high-retention shorts open on a
  visible anomaly question), then let background arrive only as needed to resolve that tension.
- **Anticipation outlasts surprise (Mackendrick).** A sudden unannounced pop-in startles for half a second. Showing
  six dominoes lined up on the table *before* the first one tips creates *"expectation mingled with uncertainty"* for
  minutes. Put the physical setup on the table a beat early so the viewer's mind leans forward asking when and how it
  will move.
- **Alternate train-track sequence with reflection (Ira Glass).** Pure event sequences (`this happened, then this`)
  without meaning feel like trivia; pure thesis statements without concrete sequence lose 90%+ of cold viewers in
  seconds. Alternate tight causal chains with brief, plain-spoken moments of reflection (*here is what that breaks*),
  and plant an unanswered question (bait) right before every major act break.
- **Show a mind weighing evidence (Phillip Lopate, *"In Search of the Centaur"*).** A strong essay film tracks one
  distinct human voice thinking through hard evidence, including where the numbers pull two ways, rather than reading
  out settled bullet points like an institutional explainer.

---

## 3. Explaining complex ideas visually

- **Concrete instance first, abstraction second (Grant Sanderson / 3Blue1Brown; Bret Victor, *"Up and Down the Ladder
  of Abstraction"*).** Never put an abstract axis, equation, or summary table on screen cold. Start on one concrete,
  tangible instance (`1` paper, `1` prediction, `1` failure case) until its behavior is obvious. Step up one rung of
  Victor's ladder to sweep across the parameter space (`722` papers raining onto the desk, `34` appendix dominoes),
  then zoom back down to inspect a specific outlier. Let formal labels arrive *after* the visual intuition is felt, as
  shorthand for what the viewer already saw.
- **Transform in place instead of wiping and redrawing (Sanderson; Charles & Ray Eames, *Powers of Ten*).** Cutting
  between disconnected diagrams forces the viewer to rebuild spatial coordinates after every edit. Keep a continuous
  world or a steady scale invariant (`Powers of Ten`'s metric frame and `Base.gauge` readout): pan across the same
  desk, or morph/re-arrange the existing props in place so structural equivalence is seen directly.
- **Tufte's four screen rules (Edward Tufte, *Envisioning Information* & *Visual Explanations*):**
  1. **Micro/Macro readings:** Build big macro shapes out of real, legible micro-units (`722` individually typeset
     papers forming the pile; `34` individually labeled dominoes forming the wave). Both the wide view and a zoomed
     still reward inspection.
  2. **Small multiples:** When comparing `4` to `12` cases or prediction chains, lock the coordinate frame, scale,
     and typography, and vary *only* the content. Never invent decorative layout variations from card to card that
     force the viewer to re-learn how to read the screen.
  3. **`1 + 1 = 3` (strip container clutter):** Two heavy parallel border lines create a third bright strip of
     negative-space visual noise between them. Separate information layers using position, whitespace, tint, and font
     weight rather than nested rectangles and grid cages.
  4. **Direct labeling:** Place labels right beside the curve, domino, or step they identify. Never force the viewer's
     eye to jump between a graphic and a separate corner legend.

- **Graphs, memes, and screenshots from the essay (`./film <film> ingest`):**
  1. **Pull every embedded image first.** Run `./film <film> ingest <url_or_file>` so every chart, meme, tweet, and
     screenshot lands in `films/<film>/assets/` with a `manifest.json`. `./film <film> audit` flags any extracted
     asset that was neither staged in a scene nor explicitly logged as skipped in `PRODUCTION_LOG.md`.
  2. **Never redraw a meme, screenshot, or archival receipt.** Redrawing a meme or tweet in clean vector fonts kills
     both the humor and the documentary proof. Stage the actual image on card stock (`P.meme_card(s.asset('fig_02.png'))`
     on the 16:9 desk, or `"fit": "card"` in a 9:16 short), hold `1.5 to 2.5 s` so the viewer gets the joke before
     commenting, and never explain the punchline in prose.
  3. **Graphs: real artifact vs live curve.** Keep the real chart image (`P.figure_sheet(s.asset('fig_01.png'), tag='FIG. 1')`
     or `"fit": "card"` -> `snap`) whenever dense empirical points, multi-series comparisons, or published formatting
     carry the authority; use `loc(ox, oy, rot, *fig.uv(u, v))` to circle or point at the exact `(u, v)` spike in red
     marker. Redraw a chart in code *only* when drawing the curve stroke by stroke builds dramatic anticipation, and
     measure coordinates from the ingested PNG rather than guessing by eye. Always show the full axes briefly before
     zooming into one anomaly.

---

## 4. Editing, eye-trace, and the gutter

- **Cut on the cognitive blink (Walter Murch, *In the Blink of an Eye*).** People blink at the exact instant one
  thought finishes and the next begins. Murch's **Rule of Six** ranks what matters in a cut from top to bottom:
  Emotion (`51%`), Story (`23%`), Rhythm (`10%`), Eye-trace (`7%`), 2D screen plane (`5%`), and literal 3D room
  continuity (`4%`). Sacrifice from the bottom up: a cut that lands on the emotional and intellectual turn works even
  across a jump in space, whereas a spatially tidy cut that misses the thought beat feels dead.
- **Guard eye-trace across every cut (Murch).** Know the `(x, y)` screen coordinates where the viewer's eye rests on
  the last frame of Shot A, and place Shot B's primary focal point near that same spot (or use motion to carry the
  gaze across before cutting). On a 2-second vertical shot, hunting from bottom-right to top-left wastes half the
  shot's duration.
- **Pick transition types deliberately (Scott McCloud, *Understanding Comics*).**
  - *Action-to-action* and *Subject-to-subject* drive crisp, causal argument momentum.
  - *Aspect-to-aspect* holds time still and wanders across two or three quiet details of the same space (a lamp, a
    margin note, a stamped corner). Drop an *aspect-to-aspect* breath after dense analytical runs so long films never
    turn exhausting.
  - **Trust the gutter (closure):** Show Setup A and Evidence B, and give the viewer `0.4 to 0.8 s` to mentally
    connect them *before* the caption or stamp states Conclusion C.

---

## 5. Physical motion, staging, and grid hierarchy

- **One unmistakable focal action at a time (Frank Thomas & Ollie Johnston, *The Illusion of Life*).** *Staging* means
  a viewer squinting at the screen can tell in an instant where to look. Never slide a prop in, pan the camera, draw a
  marker line, and swap a caption simultaneously; stagger them in clear sequence.
- **Asymmetric physics, anticipation, and settle (Thomas & Johnston).** Real objects never move on symmetric sine
  curves:
  - **Drops and stamps** accelerate smoothly into hard contact (`ei(t, 2)`), paired with an instant stop or tiny
    camera micro-shake (`shakes`).
  - **Hand slides and camera pushes** launch decisively and decelerate over a long tail (`eo(t, 3)`), or overshoot by
    a hair (`back(t, 1.4)`) when tactile weight fits.
  - **Anticipation:** Preceding a major camera zoom or cascade with `0.15 to 0.25 s` of quiet stillness (or a tiny
    pullback) gives the move physical weight.
- **Overlapping action (ban synchronized keyframes).** When a prop slide, a camera move, and a caption all start at
  `t = 4.00` and end at `t = 4.80`, the scene looks machine-generated. Stagger starts by `0.15 to 0.35 s`: let the
  object start moving slightly before the camera follows, and let the camera finish settling slightly after the object
  lands.
- **Grid axes and bold scale steps (Josef Muller-Brockmann, *Grid Systems in Graphic Design*; Saul Bass).** Anchor
  text and cards to a few crisp vertical alignments rather than approximate centering. Separate typographic roles with
  decisive size ratios (e.g., `108 px` headline vs `46 px` card title vs `18 px` mono tag) rather than timid
  `32 px / 28 px` steps that read like accidents.

---

## 6. The sound-picture relay

- **Relay, never duplication (Robert Bresson, *Notes on the Cinematographer*).** Bresson's rule: *"If an image is
  enough, let there be no sound. If a sound is enough, let there be no image."* Treat eye and ear as runners passing a
  baton:
  - Let a physical sound precede the image (`aeon` S01 clicks the desk lamp on in pitch blackness before the desk
    appears).
  - Pull drums or music out for one beat right before a decisive visual turn or closing card so the visual lands in
    sudden quiet.
- **Synchresis and selective foley (Michel Chion, *Audio-Vision*).** *Synchresis* is the brain's instant fusion of a
  crisp recorded sound with a simultaneous visual change, giving flat 2D sprites physical mass. Synchresis breaks when
  *every* sprite makes noise: in a 722-paper storm (`aeon` S02), give the first 5 individual sheets crisp, full-level
  impacts (`vol=0.9`), thin out the crowd (`vol=0.4` on every 6th sheet), and leave small background motions silent.
- **Construct silence out of contrast (Bresson, Chion).** Digital zero (`0.0`) sounds like a broken audio track. Real
  cinematic silence is a faint room tone or held two-note pad left exposed when foley or percussion abruptly drops
  away.

---

## 7. Six-point pre-script check (run before writing scene or batch code)

1. **Topic reading & conceit:** Did you read primary sources around the piece's topic and define one physical grammar
   (rather than generic icons)?
2. **Tension first:** Does second 1 open inside a concrete anomaly, artifact, or question, with zero throat-clearing
   exposition?
3. **Concrete before abstract:** Does every chart, multi-item sweep, or thesis claim start on one tangible instance
   before zooming out?
4. **No "see-say":** On every beat, is the picture proving, contrasting, or advancing beyond what the caption already
   says in words?
5. **Eye-trace & stagger:** Across cuts and camera moves, does the viewer's eye stay anchored, with prop, camera, and
   caption keyframes staggered rather than robotic?
6. **Sound relay:** Where does sound lead picture, which hero impacts carry weight, and where did you leave deliberate
   quiet before the turn?

---

## Primary references

- **Editing & visual essays:** Walter Murch, *In the Blink of an Eye* (2nd ed., 2001); Tony Zhou & Taylor Ramos,
  *"Postmortem: Every Frame a Painting"* (2017); Scott McCloud, *Understanding Comics* (1993), ch. 3.
- **Essay film & dramatic direction:** Phillip Lopate, *"In Search of the Centaur: The Essay-Film"* (1992); Chris
  Marker, *Letter from Siberia* (1958); Harun Farocki, *Schnittstelle / Interface* (1995); Alexander Mackendrick, *On
  Film-Making* (2004); Ira Glass, *"Storytelling"* broadcast lectures.
- **Visual explanation & typography:** Edward Tufte, *Envisioning Information* (1990) & *Visual Explanations* (1997);
  Bret Victor, *"Up and Down the Ladder of Abstraction"* (2011); Grant Sanderson, 3Blue1Brown visual-first design
  notes; Charles & Ray Eames, *Powers of Ten* (1977); Josef Muller-Brockmann, *Grid Systems in Graphic Design* (1981);
  John Ruskin, *"The Nature of Gothic"* (1853).
- **Motion & sound:** Frank Thomas & Ollie Johnston, *The Illusion of Life* (1981); Robert Bresson, *Notes on the
  Cinematographer* (1975); Michel Chion, *Audio-Vision: Sound on Screen* (1990).
