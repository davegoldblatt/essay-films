# What to Expect From Aeon

The first film made with this toolkit, and the worked example for the next one.

- Essay: [What to Expect From Aeon](https://davesquickhits.substack.com/p/what-to-expect-from-aeon), Dave Goldblatt, Quick Hits, 28 November 2026
- Film: https://youtu.be/qYpzRWO-CB4
- 23:59, 1920x1080, 30 fps, 43,158 frames, 20 scenes, 439 sound events
- Music: three tracks by Dave, made with Suno: "Uneasy Silence", "Curious Forward Motion", "A Quiet Morning"

Everything happens on one desk seen from above. Machine output arrives printed and gets a green stamp. Human
understanding is pencil and red marker, drawn stroke by stroke. The predictions are dominoes. The light runs from a
desk lamp at night to morning through the blinds. The readout top right is log-perplexity: 0.76 until the dam
breaks, then 0.70 in green.

## Files

| File | What it holds |
| --- | --- |
| `film.py` | Title, links, running order |
| `base.py` | The perplexity readout every scene shares |
| `scenes_a.py` | Act one, the night it happened: `s01` to `s07` |
| `scenes_b.py` | The curve, the pipeline, the 34-domino appendix, Tier 0, the premise, the coda, the title: `s09` to `s16` |
| `chains_data.py` | The six prediction chains as data: captions, odds, dates, follow-on dominoes |
| `scenes_c.py` | One scene builder for all six chains (`c1` to `c6`), plus each chain's vignette |
| `score.py` | The music plan |
| `music/` | The three tracks and their stems |
| `PRODUCTION_LOG.md` | What was read, decided, rejected, fixed, and what nobody has checked |
| `history/` | Sound versions 1 and 2, both rejected as harsh. Kept for the comparison |

## Running order

| Scene | Starts | Runs | Label on screen |
| --- | --- | --- | --- |
| `s01` | 0:00 | 0:23 | October 6, 2026 |
| `s02` | 0:23 | 0:21 | Earlier That Day |
| `s03` | 0:44 | 0:35 | The Proof |
| `s04` | 1:19 | 0:33 | November 20, 2026 |
| `s05` | 1:52 | 0:16 | 17,000,000 Lines |
| `s06` | 2:09 | 0:32 | Taste |
| `s07` | 2:42 | 0:50 | The Bottleneck |
| `s09` | 3:32 | 0:43 | 0.70 Is Not Just Vibes |
| `s10` | 4:15 | 1:20 | Comprehension Sold Separately |
| `c1` | 5:36 | 3:23 | Chain 1 of 6: The Archives |
| `c2` | 8:59 | 2:38 | Chain 2 of 6: Xenomathematics |
| `c3` | 11:38 | 2:47 | Chain 3 of 6: Fast-Readout Biology |
| `c4` | 14:25 | 2:12 | Chain 4 of 6: The Robotic Furnace |
| `c5` | 16:37 | 2:29 | Chain 5 of 6: Software Moats |
| `c6` | 19:07 | 2:25 | Chain 6 of 6: The Always-On Daemon |
| `s12b` | 21:32 | 0:09 | Appendix: 34 Predictions |
| `s13` | 21:41 | 0:39 | Tier 0 |
| `s14` | 22:21 | 0:31 | The Premise |
| `s15` | 22:52 | 0:49 | The Split |
| `s16` | 23:42 | 0:16 | (title card) |

The numbering skips `s08` and `s11`. `s12`, the first 55-second version of the predictions, is still in
`scenes_b.py` and is left out of the running order.

## Rebuild it

    ./film aeon render --jobs 2
    ./film aeon assemble            # -> films/aeon/out/aeon.mp4

The published master is 746,753,921 bytes, SHA-256 `70a7a970...9c291b`, -22.3 LUFS integrated, -1.4 dBFS true peak.
Assembling from the original scene renders reproduces it byte for byte. Those scene renders are not in git. Frames
drawn afresh matched the originals on every frame sampled (120 across the 20 scenes) with the library versions in
`requirements.txt`. Other versions may differ by a few pixel values.

## What to borrow

- `chains_data.py` + `scenes_c.py`: a long, repeated structure built from a table by one scene builder.
- `Open` in `scenes_a.py`: carrying a desk full of objects across a cut.
- `S02`: 722 objects landing, cheap because each is baked on landing.
- `Late` in `scenes_b.py`: changing the readout for every scene after a turning point.
- `score.py`: one loop under 16 minutes, kept from wearing out by switching arrangement with stems.

## Known gaps

- The sound effects and the music balance were set by measurement. The agent that built them has not heard them.
- Odds and dates on the dominoes are the essay body's figures. The essay's appendix differs on several.
- The chart in `s09` is redrawn from the essay's image by eye.
