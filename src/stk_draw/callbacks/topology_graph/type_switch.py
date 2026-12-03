"""
Topology Type Switch Callbacks
==============================


Callbacks that keep one topology graph per topology type, and convert the
open graph to another type.
"""

from dash import callback, Input, Output, State, Patch
from dash.exceptions import PreventUpdate

from components.common.notification import notify
from topology_graph.topology_graph import TopologyGraph
from topology_types.registry import (
    TOPOLOGY_TYPES,
    topology_type_from_path,
    topology_type_path,
)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graphs", "data"),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Input("url", "pathname"),
    State("graph", "data"),
    State("graphs", "data"),
    # Also on load, for a type opened directly by its URL
    prevent_initial_call="initial_duplicate",
)
def switch_type_graph(pathname, graph_data, graphs):
    """Put away the previous type's graph and show the open type's graph
    (a new one the first time the type is opened)."""
    page_type = topology_type_from_path(pathname)
    if page_type is None or graph_data["type"] == page_type:
        raise PreventUpdate
    graphs = {**graphs, graph_data["type"]: graph_data}
    page_graph = graphs.pop(page_type, None)
    if page_graph is None:
        page_graph = TopologyGraph(page_type).to_dict()
    return page_graph, graphs, None, None


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("graphs", "data", allow_duplicate=True),
    Output("url", "pathname", allow_duplicate=True),
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("graph-selected-edges", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-change-type-button", "n_clicks"),
    State("graph-type-select", "value"),
    State("graph", "data"),
    State("graphs", "data"),
    prevent_initial_call=True,
)
def change_graph_type(n_clicks, new_type, graph_data, graphs):
    """Convert the open graph to the selected type and open that type with
    it. It replaces that type's previous graph, and the type it came from
    starts with a new graph next time it is opened."""
    if not new_type or new_type == graph_data["type"]:
        raise PreventUpdate
    old_label = TOPOLOGY_TYPES[graph_data["type"]].label.lower()
    new_label = TOPOLOGY_TYPES[new_type].label.lower()
    graph_patch = Patch()
    graph_patch["type"] = new_type
    return (
        graph_patch,
        {key: graph for key, graph in graphs.items() if key != new_type},
        topology_type_path(new_type),
        None,
        None,
        notify(
            f"Converted topology graph {graph_data['name']} from {old_label} to {new_label}",
            "success",
            duration=3000,
        ),
    )
