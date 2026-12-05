# Vertical Short Template (`1080x1920`)

Working 16-second 9:16 short demonstrating live `scene:<film>:<scene>:<t0>` cropping, a 12-window motion-blurred snap
zoom, a Tufte micro-to-macro `spotlight:` card (`48 px` hero title / `36 px` detail), `82 px` word-by-word stone/paper
captions with automatic `0.36 s` pre-cut bleed protection, and a 4.2-second closing card.

## Commands

    ./film short shorts/_template/short.json --audit    # pre-render craft, jump-back, and timing checks
    ./film short shorts/_template/short.json --stills   # fast check sheet (including pre/mid/post snap frames)
    ./film short shorts/_template/short.json            # renders shorts/_template/out/_template.mp4 (-14 LUFS)

To sync cuts to a music track instead of `seconds`, map the song first with `tools/song_map.py`, set `"song"` and
`"song_map"` in `short.json`, and specify `"bars": 1` or `"beats": 4` on each shot.

To run a 10-variant escalating-variance 9:16 tournament, pass a JSON file with `"defaults"` and `"variants"` (`v01` to
`v10` carrying `"variance": 1..10`, `"pitch"`, and `"stealable"`) to `./film short <variants.json>`, which renders all
10 vertical cuts and writes `out/variants/REVIEW-variants.html`.
