"""
Molecule display styles
=======================


Molecule display styles with default tube (bond) and sphere (atom) radii.
"""

# Style key -> menu label and radii
MOL_DISPLAY_STYLES = {
    "wireframe": {"label": "Wireframe", "tube": 0.03, "sphere": 0.03},
    "licorice": {"label": "Licorice", "tube": 0.2, "sphere": 0.2},
    "ball_and_stick": {"label": "Ball-and-stick", "tube": 0.15, "sphere": 0.45},
}

DEFAULT_MOL_DISPLAY_STYLE = "ball_and_stick"
