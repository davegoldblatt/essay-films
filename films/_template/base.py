"""What every scene in this film shares. Scene files start with `from base import *`."""
from essayfilm.desk import *


class Base(Desk):
    """Put film-wide choices here: the readout top right, a house light, shared colours."""
    gauge_label = 'CLAIMS CHECKED'      # the small label of the readout top right. Delete both lines for no readout.
    gauge = '0'                         # its value. A scene can make it move by overriding gauge_at(t).
