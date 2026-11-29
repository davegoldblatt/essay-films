"""What to Expect From Aeon. Dave Goldblatt, Quick Hits, 28 November 2026. 23:59."""
TITLE = 'What to Expect From Aeon'
ESSAY = 'https://davesquickhits.substack.com/p/what-to-expect-from-aeon'
VIDEO = 'https://youtu.be/qYpzRWO-CB4'


def scenes():
    """Running order. s12 (the first, 55-second cut of the predictions) is in scenes_b.py but not in the film."""
    import scenes_a, scenes_b, scenes_c
    B = {c.name: c for c in scenes_b.SCENES_B}
    return list(scenes_a.SCENES_A) + [B['s09'], B['s10']] + list(scenes_c.SCENES_C) + [B[k] for k in ('s12b', 's13', 's14', 's15', 's16')]


from score import music     # noqa: E402  the music plan; the toolkit calls music(tl)
