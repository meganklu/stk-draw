"""
Topology Graph Properties Callbacks
===================================


Callbacks for the topology graph name and type.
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
from stk_utils.topology_types import vertex_types
from components.common.notification import notify


@callback(
    Output("name-input", "value"),
    Input("graph", "data"),
)
def rename(graph_data):
    return graph_data["name"]


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("name-input", "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def save_name(name, graph_data):
    old_name = graph_data["name"]
    if name == old_name:
        # The input was set from the graph, not changed by the user
        raise PreventUpdate
    # Change graph name
    graph_patch = Patch()
    graph_patch["name"] = name
    return (
        graph_patch,
        notify(f"Renamed topology graph {old_name} to {name}", "success"),
    )


@callback(
    Output("type-select", "value"),
    Output("vertex-type-select", "data", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("graph", "data"),
    State("type-select", "value"),
    State("selected-vertices", "data"),
    prevent_initial_call=True,
)
def set_type(graph_data, current_type, selected_vertices):
    if not graph_data["type"]:
        return None, [], None
    if graph_data["type"] == current_type:
        if selected_vertices:
            raise PreventUpdate
        return no_update, no_update, None
    return (
        graph_data["type"],
        vertex_types(graph_data["type"]),
        None,
    )


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("vertex-type-select", "data"),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("type-select", "value"),
    prevent_initial_call=True,
)
def change_type(type):
    if not type:
        raise PreventUpdate
    graph_patch = Patch()
    graph_patch["type"] = type
    return (
        graph_patch,
        vertex_types(type),
        None,
        notify(f"Graph type changed to {type}", "success"),
    )
