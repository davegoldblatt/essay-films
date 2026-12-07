# The AI Skeptic's Prayer (`films/prayer`)

Essay Film #2 in `essay-films`, adapted from Dave Goldblatt's Substack essay **"The AI Skeptic's Prayer"** (`https://davesquickhits.substack.com/p/the-ai-skeptics-prayer`, 541 words / 52 verbatim sentences across 6 escalating stanzas + 2-line coda).

## Contents
- `film.py`, `poster.py`, `base.py`, `scenes_a.py`, `scenes_b.py`, `score.py`, `essay_data.py`: Flagship 16:9 diptych master (`out/prayer.mp4`, `4:37.5`), built on `essayfilm.editorial` (`DiptychScene`, `FontMetrics`, `GifClip`).
- `variants.py`: Stage 1 10-world escalating-variance tournament (`./film prayer variants`).
- `build_shorts_assets.py` + `../../shorts/prayer_01..03/short.json`: 3 companion `1080x1920` vertical shorts (`-14.0 LUFS`).
- `PRODUCTION_LOG.md`: Primary sources & composition texts read, 10-variant synthesis, prop/citation inventory, Suno v6 prompt block, and QA notes.

## Commands

    ./film prayer dur
    ./film prayer audit
    ./film prayer render --jobs 4
    ./film prayer assemble
    .venv/bin/python films/prayer/build_shorts_assets.py
    ./film short shorts/prayer_01/short.json
