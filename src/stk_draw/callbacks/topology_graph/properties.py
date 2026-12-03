"""
Topology Graph Properties Callbacks
===================================


Callbacks for the topology graph name and vertex type options.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
    Patch,
)
from dash.exceptions import PreventUpdate
from topology_types.registry import TOPOLOGY_TYPES
from components.common.notification import notify


@callback(
    Output("graph-name-input", "value"),
    Input("graph", "data"),
)
def set_graph_name_input(graph_data):
    return graph_data["name"]


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graph-name-input", "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def change_graph_name(name, graph_data):
    old_name = graph_data["name"]
    if name == old_name:
        # The input was set from the graph, not changed by the user
        raise PreventUpdate
    # Change graph name
    graph_patch = Patch()
    graph_patch["name"] = name
    return (
        graph_patch,
        notify(f"Renamed topology graph {old_name} to {name}", "success", duration=3000),
    )


@callback(
    Output("graph-vertex-type-select", "data"),
    Output("graph-vertex-type-select", "value", allow_duplicate=True),
    Input("graph", "data"),
    State("graph-vertex-type-select", "data"),
    State("graph-selected-vertices", "data"),
    prevent_initial_call="initial_duplicate",
)
def set_vertex_type_options(graph_data, options, selected_vertices):
    """Offer the vertex types of the graph's topology type."""
    topology_type = TOPOLOGY_TYPES.get(graph_data["type"])
    types = topology_type.vertex_types if topology_type else []
    if types == options:
        if selected_vertices:
            raise PreventUpdate
        return no_update, None
    return types, None
