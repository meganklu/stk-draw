"""
Workspace Callbacks
===================


Callbacks for the workspace splitters that hold the cards.
"""

from dash import (
    callback,
    Input,
    Output,
)


@callback(
    Output("workspace", "sizes"),
    Output("views-splitter", "sizes"),
    Input("reset-workspace-layout-button", "n_clicks"),
)
def reset_workspace_layout(n_clicks):
    return ["8rem", 100], [50, 50]


@callback(
    Output("reset-workspace-layout-button", "disabled"),
    Input("workspace", "style"),
)
def enable_workspace_layout_buttons(workspace_style):
    return workspace_style != {}

@callback(
    Output("reset-workspace-style-tooltip", "disabled"),
    Input("reset-workspace-layout-button", "disabled"),
)
def enable_workspace_layout_tooltips(disabled):
    return not disabled


@callback(
    Output("workspace-layout-card", "data-status"),
    Input("workspace", "style"),
)
def set_workspace_layout_card_color(workspace_style):
    if workspace_style == {}:
        return "primary"
    return "danger"
