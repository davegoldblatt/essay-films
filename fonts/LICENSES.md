# Fonts

Every font here is open-licensed and may be bundled and used in published films. Keys are the names `engine.FONTS` uses.

| File | Family | Licence | Source |
| --- | --- | --- | --- |
| `Newsreader-*.ttf` | Newsreader | SIL OFL 1.1 | @fontsource/newsreader |
| `JBMono-*.ttf` | JetBrains Mono | SIL OFL 1.1 | @fontsource/jetbrains-mono |
| `Anton-Regular.ttf` | Anton | SIL OFL 1.1 | Google Fonts |
| `Caveat-*.ttf` | Caveat | SIL OFL 1.1 | @fontsource/caveat |
| `Gochi.ttf` | Gochi Hand | SIL OFL 1.1 | @fontsource/gochi-hand |
| `Kalam-*.ttf` | Kalam | SIL OFL 1.1 | @fontsource/kalam |
| `Reenie.ttf` | Reenie Beanie | SIL OFL 1.1 | @fontsource/reenie-beanie |
| `Nothing.ttf` | Nothing You Could Do | SIL OFL 1.1 | @fontsource/nothing-you-could-do |
| `Marker.ttf` | Permanent Marker | Apache 2.0 | @fontsource/permanent-marker |
| `RockSalt.ttf` | Rock Salt | Apache 2.0 | @fontsource/rock-salt |
| `SpecialElite.ttf` | Special Elite | Apache 2.0 | @fontsource/special-elite |
| `lmroman10-*.otf`, `lmsans10-bold.otf` | Latin Modern | GUST Font License | system package |
| `DejaVuSans-Bold.ttf` | DejaVu Sans | Bitstream Vera / DejaVu licence | system package |

Adding a font: check its licence first, drop the file here, add a key to `FONTS` in `essayfilm/engine.py`, and add a row.
DejaVu is the fallback for glyphs a font lacks, so keep it.
