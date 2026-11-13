"""
Navigation Drawer Callbacks
===========================


Callbacks for opening and closing the navigation drawer.
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
)


@callback(
    Output("nav-drawer", "opened"),
    Output("nav-drawer-burger-button", "opened"),
    Input("nav-drawer", "opened"),
    Input("nav-drawer-burger-button", "opened"),
)
def open_nav_drawer(drawer_opened, button_opened):
    opened = drawer_opened if ctx.triggered_id == "nav-drawer" else button_opened
    return opened, opened
