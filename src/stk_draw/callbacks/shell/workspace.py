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


def workspace_shown(page_style, workspace_style):
    """Whether the workspace page is open and showing the workspace."""
    return page_style == {} and workspace_style == {}


@callback(
    Output("reset-workspace-layout-button", "disabled"),
    Input("workspace-page", "style"),
    Input("workspace", "style"),
)
def enable_workspace_layout_buttons(page_style, workspace_style):
    return not workspace_shown(page_style, workspace_style)

@callback(
    Output("reset-workspace-style-tooltip", "disabled"),
    Input("reset-workspace-layout-button", "disabled"),
)
def enable_workspace_layout_tooltips(disabled):
    return not disabled


@callback(
    Output("workspace-layout-card", "data-status"),
    Input("workspace-page", "style"),
    Input("workspace", "style"),
)
def set_workspace_layout_card_color(page_style, workspace_style):
    if workspace_shown(page_style, workspace_style):
        return "primary"
    return "danger"
