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
    Output("nav-drawer", "opened", allow_duplicate=True),
    Output("nav-drawer-burger-button", "opened"),
    Input("nav-drawer", "opened"),
    Input("nav-drawer-burger-button", "opened"),
    prevent_initial_call=True,
)
def open_nav_drawer(drawer_opened, button_opened):
    opened = drawer_opened if ctx.triggered_id == "nav-drawer" else button_opened
    return opened, opened


@callback(
    Output("nav-drawer", "opened", allow_duplicate=True),
    Input("graph-change-type-button", "n_clicks"),
    Input("graph-open-type-button", "n_clicks"),
    Input("reset-workspace-layout-button", "n_clicks"),
    prevent_initial_call=True,
)
def close_nav_drawer_on_button_click(*n_clicks):
    return False
