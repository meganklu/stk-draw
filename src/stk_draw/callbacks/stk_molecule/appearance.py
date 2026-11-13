"""
stk Molecule Appearance Callbacks
=================================


Callbacks for the appearance of the stk molecule view: tube and sphere radii.
The building block view uses the same radii.
"""

from callbacks.common.radius import radius_callbacks
from settings.config import MOL_RADII


radius_callbacks("mol", MOL_RADII)
