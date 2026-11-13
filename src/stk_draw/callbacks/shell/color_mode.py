"""
Color Mode Callbacks
====================


Callbacks for switching the views between light and dark mode.
"""

import time
from dash import (
    callback,
    Input,
    Output,
)
from settings.atom_colors import LIGHT_BACKGROUND, DARK_BACKGROUND


@callback(
    Output("graph-view", "background"),
    Output("mol-view", "background"),
    Output("bb-view", "background"),
    Output("graph-view", "triggerRender"),
    Output("mol-view", "triggerRender"),
    Output("bb-view", "triggerRender"),
    Input("color-mode-toggle", "computedColorScheme"),
)
def change_view_color_mode(color_mode):
    background = LIGHT_BACKGROUND if color_mode == "light" else DARK_BACKGROUND
    color = [c / 255 for c in background]
    # Force render to change background color
    render = time.time()
    return color, color, color, render, render, render
