"""The AI Skeptic's Prayer — Dave Goldblatt (Dave's Quick Hits, 20 Nov 2026)."""
from score import music

TITLE = "The AI Skeptic's Prayer"
ESSAY = "https://davesquickhits.substack.com/p/the-ai-skeptics-prayer"
VIDEO = "https://youtu.be/L_cCIdJbBAU"


def scenes():
    """Running order for the flagship 16:9 synthesis master."""
    from scenes_a import S01, S02, S03
    from scenes_b import S04, S05, S06, S07
    return [S01, S02, S03, S04, S05, S06, S07]
