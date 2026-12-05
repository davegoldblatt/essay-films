# Short-form vertical video (9:16 cuts and essay trailers)

Empirical rules for 1080x1920 vertical cuts (Quick Hits essay teasers, standalone findings, and 15 to 25 second
shorts) on YouTube Shorts, TikTok, Instagram Reels, Facebook Reels, and X. Every number below comes from a 200-video
logged-out feed audit, YouTube Studio retention splits across dozens of published Shorts, and batch production logs.
Pair these format mechanics with the visual-rhetoric, eye-trace, and sound-relay rules in [CRAFT.md](CRAFT.md).

## 1. What holds cold viewers in the feed

Logged-out feeds route videos almost entirely to strangers (over 93% non-subscribers on Shorts, 99%+ non-followers on
Reels). Median length is 15 seconds on Shorts and 20 seconds on TikTok, and a third of feed videos run 8 seconds or
under. Completion and swipe-away rate ("Stayed to watch") are the primary gates.

- **Open with a concrete "Why" or "What" question about an anomaly on screen.** Shorts opening with a plain question
  about a specific visible detail held 36.6% to 59.6% of viewers. Slogan or thesis-statement titles ("Everyone works
  faster", "Start with one...") held 3.1% to 9.5%. Another proven outlier pattern in technical niches is
  `"This [concrete thing] does [unexpected action]"`.
- **Show the object of the question in second one.** The thing the title asks about must be clearly visible in frame 1,
  above the lower-middle title zone (top 60% of frame height).
- **Do not open on a sung hook or jingle.** Opening on sung lyrics over wide shots reads immediately as an ad and
  drove the worst swipe-away rates. Start with either real spoken voice/foley for the first 2 to 3 seconds or an
  instrumental riff on beat 1, saving any vocal hook for the closing payoff or end card.
- **Cut the theory; show the problem, then the payoff.** Viewers drop off when a speaker launches into abstract
  mechanism before showing the concrete failure or result. Lead with the visible tension, keep explanations to one
  plain sentence, and give each visual shot enough time to register.
- **Design for both sound-on and sound-off.** Roughly 80%+ of TikTok and Shorts plays are sound-on while Facebook and
  workplace feeds skew muted. Every cut must make complete sense muted via its on-screen title and captions, while
  landing cleanly on musical beats with sound on.
- **Pick durable formats, not trend sounds.** Audio trends peak and close in 7 to 10 days. Structural formats (a
  concrete anomaly + explanation, desk breakdown, before-and-after proof, or a named and numbered series like
  `No. 01`) compound returning viewers over months.
- **Match format to platform.** Vertical 9:16 video drives discovery on Shorts, Reels, and TikTok. On X and LinkedIn,
  high-density static graphic spec sheets, charts, and multi-panel cards consistently earn higher bookmark and repost
  rates than 90-second native videos (where average watch time drops around 16 seconds).

## 2. 1080x1920 geometry, safe zones, and typography

Cold mobile feeds frequently stream at 360p to 720p (87 of 100 sampled Shorts played at 360x640; half of TikTok web
plays arrived at 540p). Fine lines, distant details, and small type vanish.

| Element | Specification (on 1080x1920 canvas) | Why |
| --- | --- | --- |
| Keep-clear margins | Top `240 px`, bottom `440 to 660 px`, right `140 px` | Platform search bars, account captions, audio tickers, and right-rail like/share buttons cover these bands. |
| Safe text column | `x = 64` to `x = 924` (`860 px` max width), `y = 262` to `y = 1450` | Keeps left-aligned copy clear of right-edge icons and bottom chrome. |
| Background shade | Vertical black alpha gradient: `55%` at `y=0%` -> `0%` at `26%..46%` -> `86%` at `74%` -> `90%` at `100%` | Guarantees crisp contrast over bright or busy imagery without ugly rectangular text plates or letter outlines. |
| Opening headline | `108 px` bold tight sans (`-0.03 em` tracking), sentence case, max 3 lines | Sentence case reads like a human thought rather than a poster ad; reserve ALL CAPS for small `15 to 22 px` mono tags. |
| Running captions | `86 px`, left-aligned in the lower-middle safe band | Must read effortlessly on a 360p phone screen. In word-by-word mode, render the newest word in white and prior words in warm stone (`#cfcabf`). |
| Cards, tables, UI rows | Spotlight a single card at `46 px / 34 px` rather than stacking 3+ rows at `26 px` | Three stacked 26 px rows blur on phone feeds. Show the overview briefly, then expand one hero row full-width. |
| Film grain & corner marks | Omit on moving feed video | Grain eats H.264 bitrate on motion, and corner ticks sit underneath app UI buttons. |

Run `python tools/check_video.py safezone frame.png` to overlay safe-zone guides and verify margins before a batch.

## 3. Pacing, cuts, and camera motion

1. **Title reading floor:** Hold the opening title at least `0.28 s` per word (`1.8 to 2.0 s` for 5 to 6 words;
   `2.2 to 2.4 s` minimum for 7 to 8 words). Keep the opening visual calm while the viewer reads.
2. **Minimum shot length:** At least one bar of a mid-tempo track (`~2.3 to 2.4 s` at 100 to 104 BPM), or two bars on
   fast double-time tracks. Never machine-gun cold viewers with sub-second cuts of unfamiliar material.
3. **End card hold:** Hold the closing attribution or takeaway card `4.0 to 5.0 s` so a new viewer can actually read
   what the series is and where to find it.
4. **Caption clearance before cuts:** If captions linger after their end timestamp (e.g., `0.30 s`), set caption end
   times at least `0.36 s` before the next cut so rounding never leaves a 1-frame ghost caption on the incoming shot.
5. **Continuous-scene rule (no jump-backs):** Two consecutive shots of the same visual source must either:
   - **Continue seamlessly** from the exact crop and timestamp where the previous shot ended (if holding a still first,
     freeze frame 0 of the clip itself rather than cutting from a separately cropped master still), or
   - **Cut decisively** at least `15%` tighter or wider while advancing forward in time.
6. **Beat cuts yes; beat bounces no:** Cutting shots on bar or half-bar hits (`tools/song_map.py`) feels tight.
   Pulsing or zooming the picture on every beat looks harsh and slightly out of sync on phone playback; leave
   per-beat zoom pulses and cut flashes off.
7. **One snap zoom at most:** A rapid 4-frame zoom onto a key detail works once per short if preceded by at least
   8 wide frames for context and rendered with `12` motion-blur sub-windows (`5` windows look stepped). A second snap
   in the same short weakens the first.
8. **Wide-to-vertical crop math & uncropped graphs/memes:** A `9:16` window cut from a `1920x1080` (`16:9`) source is
   only `607 px` wide (a `1.78x` upscale). Pick crop centers manually by eye for live-action or desk scenes. For
   **graphs, charts, tweets, and memes** (`image:` shots), set `"fit": "card"` so the full axes and punchline text
   appear uncropped in the safe middle band (`y = 356..1260`); combine `"fit": "card"` with `"snap": [cx, cy, h]` to
   show the whole chart or meme for `0.8 s` and then snap-zoom into the key anomaly.

## 4. Export settings and pre-publish QA

- **Master encode:** `1080x1920`, H.264 (`libx264`), `yuv420p`, `10+ Mbps` (`-crf 17` or `-b:v 12M`), AAC `256 kbps`
  at `48 kHz`, `-movflags +faststart`, integrated loudness `-14.0 LUFS`, true peak `<= -1.0 dBTP`.
- **Frame rate:** `30 fps` for purely procedural renders; `24 fps` whenever the timeline is built from `24 fps` clips
  (rendering 24 fps clips at 30 fps duplicates every fifth frame). Note that TikTok re-encodes 24 fps uploads, so keep
  source bitrates high.
- **10-variant tournament & batch pilot rule:** When exploring a new Quick Hits short format or essay hook, pass a
  10-variant manifest (`{"defaults": {...}, "variants": [v01..v10]}` with `variance: 1..10`, `pitch`, and `stealable`)
  to `./film short shorts/<name>/variants.json` to render 10 escalating-variance 9:16 cuts + `out/variants/REVIEW-variants.html`,
  let Dave pick the base winner, and fold in the best hook, snap-zoom, spotlight, or ending beat from the runners-up.
  On multi-short series batches, render **3 pilot cuts** first, run automated checks, and watch/listen at full speed
  before rendering the full batch:

```bash
python tools/check_video.py cuts out/short_01.mp4 --shots out/short_01.json
python tools/check_video.py motion out/short_01.mp4
python tools/check_video.py audio out/short_01.mp4 --speech
python tools/build_review_page.py out/*.mp4 --out out/REVIEW.html
```

- **Publishing hygiene:** Upload the clean master directly to each platform (never cross-post watermarked downloads).
  On Instagram web, switch the crop selector from `1:1` to `9:16` before captioning. Pin a specific discussion
  question on YouTube and Instagram immediately at publish time; on TikTok (which removed comment pinning), post the
  question as the first comment right after upload.
