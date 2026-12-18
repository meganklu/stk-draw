"""
Topology Graph File Callbacks
=============================


Callbacks for creating topology graphs (opening and saving are in
callbacks/shell/open.py and callbacks/shell/save.py).
"""

from dash import (
    callback,
    Input,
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
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-new-button", "n_clicks"),
    State("url", "pathname"),
    prevent_initial_call=True,
)
def new_graph(n_clicks, pathname):
    """New empty graph of the open topology type."""
    page_type = topology_type_from_path(pathname)
    if page_type is None:
        raise PreventUpdate
    graph = TopologyGraph(page_type)
    label = TOPOLOGY_TYPES[page_type].label.lower()
    return (
        graph.to_dict(),
        None,
        None,
        notify(f"New {label} topology graph created", "success", duration=3000),
    )
