"""
Config
======


Initial display settings shared by the layout and callbacks.
"""

from settings.molecule_display_styles import (
    DEFAULT_MOL_DISPLAY_STYLE,
    MOL_DISPLAY_STYLES,
)

# Temporary settings for taking high resolution, consistent publication screenshots
PUBLICATION_MODE = False

# Tube and sphere radii of each view, and how much one button press changes them.
GRAPH_RADII = {"tube": 0.05, "sphere": 0.15, "step": 0.01}
MOL_RADII = {
    "tube": MOL_DISPLAY_STYLES[DEFAULT_MOL_DISPLAY_STYLE]["tube"],
    "sphere": MOL_DISPLAY_STYLES[DEFAULT_MOL_DISPLAY_STYLE]["sphere"],
    "step": 0.03,
}

# Mesh state resolution for spheres and number of sides for tubes
THETA_RESOLUTION = 150 if PUBLICATION_MODE else 30
PHI_RESOLUTION = 150 if PUBLICATION_MODE else 30
N_SIDES = 150 if PUBLICATION_MODE else 30

# View cameras use parallel (orthographic) projection, without perspective
PARALLEL_PROJECTION = PUBLICATION_MODE

# Most notifications shown at once (0 hides them)
NOTIFICATION_LIMIT = 0 if PUBLICATION_MODE else 25

# Vertex colors of the topology graph, assigned in order to new vertex types
# and (bottom to top, by position in the list) to building blocks without a
# set color
DEFAULT_PALETTE = (
    (31, 119, 180),
    (255, 127, 14),
    (44, 160, 44),
    (214, 39, 40),
    (148, 103, 189),
    (140, 86, 75),
    (227, 119, 194),
    (127, 127, 127),
    (188, 189, 34),
    (23, 190, 207),
    (252, 194, 2),
)

# Topology graph edges (VTK's default actor color)
EDGE_COLOR = (255, 255, 255)

# Vertices without a building block when coloring by building block
# assignment (same as edge color)
UNASSIGNED_COLOR = EDGE_COLOR

# Values of the topology graph's color mode segmented control
COLOR_MODE_VERTEX_TYPE = "vertex_type"
COLOR_MODE_BB = "building_block"
