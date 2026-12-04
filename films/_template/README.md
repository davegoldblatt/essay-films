# Untitled Essay Film

A film made with the essay-films toolkit. Replace this page as the film takes shape.

- Essay: (link)
- Film: (link, once it is up)
- Length:
- Music: (tracks and who made them)

## Build

    ./film _template dur            # scene lengths
    ./film _template audit          # static craft, pacing, eye-trace, and plate-margin checks
    ./film _template sheet s01      # contact sheet into films/_template/stills/
    ./film _template render --jobs 2
    ./film _template assemble       # -> films/_template/out/_template.mp4

## Keep a production log

Start `PRODUCTION_LOG.md` on day one: who decided what, what was read before choosing a direction, versions that were
rejected and why, bugs, and what nobody has watched or heard yet. `films/aeon/PRODUCTION_LOG.md` is the model.
