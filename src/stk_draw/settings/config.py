"""
Config
======


Initial display settings shared by the layout and callbacks.
"""

# Tube and sphere radii of each view, and how much one button press changes
# them. The molecule (and building block) views are drawn three times as
# large as the topology graph.
GRAPH_RADII = {"tube": 0.05, "sphere": 0.15, "step": 0.01}
MOL_RADII = {"tube": 0.15, "sphere": 0.45, "step": 0.03}
