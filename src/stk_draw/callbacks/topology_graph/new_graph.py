"""
New Topology Graph Callbacks
============================


Callbacks for the new graph menu's empty graph item.
"""

from dash import (
    callback,
    ctx,
    Input,
    no_update,
    Output,
    State,
)
from dash.exceptions import PreventUpdate
from topology_graph.topology_graph import TopologyGraph
from topology_types.registry import (
    TOPOLOGY_TYPES,
    topology_type_from_path,
)
from components.common.notification import notify


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("graph-new-confirm-modal", "opened", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-new-button", "n_clicks"),
    Input("graph-new-confirm-button", "n_clicks"),
    State("url", "pathname"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def new_graph(n_clicks, confirm_n_clicks, pathname, graph_data):
    """New empty graph of the open topology type, once confirmed if the
    current graph has vertices."""
    page_type = topology_type_from_path(pathname)
    if page_type is None:
        raise PreventUpdate
    confirmed = ctx.triggered_id == "graph-new-confirm-button"
    if graph_data["vertices"] and not confirmed:
        return no_update, no_update, no_update, True, no_update
    graph = TopologyGraph(page_type)
    label = TOPOLOGY_TYPES[page_type].label.lower()
    return (
        graph.to_dict(),
        None,
        None,
        False,
        notify(f"New {label} topology graph created", "success", duration=3000),
    )


@callback(
    Output("graph-new-confirm-modal", "opened", allow_duplicate=True),
    Input("graph-new-confirm-cancel-button", "n_clicks"),
    prevent_initial_call=True,
)
def cancel_new_graph(n_clicks):
    return False
