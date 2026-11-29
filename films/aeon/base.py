"""What every scene in this film shares. Scene files start with `from base import *`."""
from essayfilm.desk import *


class Base(Desk):
    """The desk, plus this film's running number: log-perplexity sits top right in every scene.
    It reads 0.76 until the dam breaks (see Late in scenes_b.py)."""
    gauge_label = 'LOG-PERPLEXITY'
    gauge = '0.76'
