"""Untitled Essay Film. Replace this line with the essay's title, its author, where it ran and when."""
TITLE = 'Untitled Essay Film'
ESSAY = ''          # link to the essay
VIDEO = ''          # link to the finished film, once it is up


def scenes():
    """The scene classes, in running order. A scene that is not listed here is not in the film."""
    from scenes import S01, S02
    return [S01, S02]


# Music is optional. Put tracks in this film's music/ folder as 48 kHz 16-bit WAV, then uncomment and edit.
# The function returns one stereo array for the whole film. films/aeon/score.py is a longer worked example.
#
# def music(tl):
#     from essayfilm.mix import rd, loop, env, gain
#     bed = rd(tl.music + 'bed.wav')
#     return loop(bed, tl.total) * env(tl.n, [(1.0, tl.total - 2.0)]) * gain(-10)
