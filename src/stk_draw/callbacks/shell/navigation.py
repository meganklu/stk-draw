"""
Navigation Callbacks
====================


Callbacks for switching between pages and topology types. The terms page
has its own path, and every other URL path is the workspace with the open
type (e.g., /cage). The drawer's type select shows it, and choosing another
type there enables opening it or converting the open graph to it. Types that
can be built show the workspace, and the others show a placeholder.
"""

from dash import callback, ctx, Input, Output, State, ALL, no_update

from components.pages.terms import TERMS_PATH
from topology_types.registry import (
    DEFAULT_TOPOLOGY_TYPE,
    TOPOLOGY_TYPES,
    topology_type_from_path,
    topology_type_path,
)

HIDDEN = {"display": "none"}


@callback(
    Output("workspace-page", "style"),
    Output("terms-page", "style"),
    Output("app-container", "className"),
    Output("graph-name-input", "style"),
    Input("url", "pathname"),
)
def show_page(pathname):
    """Show the terms page at its path, and the workspace everywhere else."""
    if pathname == TERMS_PATH:
        # the page grows with its text instead of filling the window, and
        # the header drops the graph name, which only the workspace uses
        return HIDDEN, {}, "app-container scroll-page", HIDDEN
    return {}, HIDDEN, "app-container", {"flex": 1}


@callback(
    Output("url", "pathname"),
    Output("graph-type-select", "value"),
    Input("url", "pathname"),
    Input("graph-open-type-button", "n_clicks"),
    State("graph-type-select", "value"),
)
def sync_url_and_type_select(pathname, n_clicks, topology_type):
    """Open the selected type, and show the open type in the select."""
    if ctx.triggered_id == "graph-open-type-button":
        path = topology_type_path(topology_type)
        return (no_update if path == pathname else path), no_update
    if pathname == TERMS_PATH:
        return no_update, no_update
    page_type = topology_type_from_path(pathname)
    if page_type is None:
        # Open the default type at the root and at unknown paths and set the select
        return (
            topology_type_path(DEFAULT_TOPOLOGY_TYPE),
            DEFAULT_TOPOLOGY_TYPE,
        )
    return no_update, (no_update if page_type == topology_type else page_type)


@callback(
    Output("workspace", "style"),
    Output("coming-soon", "style"),
    Output("coming-soon-title", "children"),
    Output("coming-soon-text", "children"),
    Output({"type": "graph-type-panel", "topology_type": ALL}, "style"),
    Input("url", "pathname"),
    State({"type": "graph-type-panel", "topology_type": ALL}, "id"),
)
def show_topology_type(pathname, panel_ids):
    """Show the workspace and panel of the open type, or a placeholder."""
    page_type = topology_type_from_path(pathname)
    panel_styles = [
        {} if panel_id["topology_type"] == page_type else HIDDEN
        for panel_id in panel_ids
    ]
    if page_type is None or TOPOLOGY_TYPES[page_type].supported:
        return {}, HIDDEN, no_update, no_update, panel_styles
    label = TOPOLOGY_TYPES[page_type].label
    return (
        HIDDEN,
        {},
        label,
        f"Building {label.lower()} topology graphs is coming soon.",
        panel_styles,
    )


@callback(
    Output("graph-open-type-button", "disabled"),
    Output("graph-change-type-button", "disabled"),
    Input("graph-type-select", "value"),
    Input("url", "pathname"),
)
def enable_graph_type_buttons(topology_type, pathname):
    """Only offer opening or converting to a type that isn't open."""
    disabled = not topology_type or (
        topology_type == topology_type_from_path(pathname)
    )
    return disabled, disabled


@callback(
    Output("graph-open-type-tooltip", "disabled"),
    Output("graph-change-type-tooltip", "disabled"),
    Input("graph-open-type-button", "disabled"),
    Input("graph-change-type-button", "disabled"),
)
def enable_graph_type_tooltips(*disabled):
    return [not d for d in disabled]


@callback(
    Output("graph-type-card", "data-status"),
    Input("graph-type-select", "value"),
)
def set_graph_type_card_color(graph_type):
    if graph_type:
        return "primary"
    return "danger"
