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

from components.shell.rail import RAIL_WIDTH


@callback(
    Output("workspace", "sizes"),
    Output("cards-splitter", "sizes"),
    Output("views-splitter", "sizes"),
    Input("reset-workspace-layout-button", "n_clicks"),
)
def reset_workspace_layout(n_clicks):
    return [RAIL_WIDTH, 100], ["8rem", 100], [50, 50]


@callback(
    Output("workspace-layout-card", "style"),
    Input("workspace-page", "style"),
    Input("workspace", "style"),
)
def show_workspace_layout_card(page_style, workspace_style):
    """Only offer the layout controls while the workspace page is open and
    showing the workspace (e.g., not the terms page or a coming-soon type). On
    smaller screens, where the workspace has no splitters, styles.css hides
    the card instead."""
    if page_style == {} and workspace_style == {}:
        return {}
    return {"display": "none"}
