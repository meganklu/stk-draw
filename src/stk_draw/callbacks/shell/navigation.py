"""
Navigation Callbacks
====================


Callbacks for switching between topology types. The URL path is the open
type (e.g., /cage) and the drawer's type select shows it. Types that can be
built show the workspace, and the others show a placeholder.
"""

from dash import callback, ctx, Input, Output, State, ALL, no_update

from topology_types.registry import (
    DEFAULT_TOPOLOGY_TYPE,
    TOPOLOGY_TYPES,
    topology_type_from_path,
    topology_type_path,
)

HIDDEN = {"display": "none"}


@callback(
    Output("url", "pathname"),
    Output("graph-type-select", "value"),
    Input("url", "pathname"),
    Input("graph-type-select", "value"),
)
def sync_url_and_type_select(pathname, topology_type):
    """Choosing a type opens it, and the select shows the open type."""
    if ctx.triggered_id == "graph-type-select":
        path = topology_type_path(topology_type)
        return (no_update if path == pathname else path), no_update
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
