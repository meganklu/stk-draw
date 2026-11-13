"""
Layout Callbacks
================


Callbacks for the window layout and navigation drawer.
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
)


@callback(
    Output("cards-container", "sizes"),
    Output("view-container", "sizes"),
    Input("reset-window-layout-button", "n_clicks")
)
def reset_window_layout(n_clicks):
    return ["8rem", 100], [50, 50]


@callback(
    Output("nav-drawer", "opened"),
    Output("nav-drawer-burger-button", "opened"),
    Input("nav-drawer", "opened"),
    Input("nav-drawer-burger-button", "opened"),
)
def open_nav_drawer(drawer_opened, button_opened):
    opened = drawer_opened if ctx.triggered_id == "nav-drawer" else button_opened
    return opened, opened
