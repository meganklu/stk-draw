"""
Topology Graph Appearance Callbacks
===================================


Callbacks for the appearance of the topology graph view.
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
    Patch,
    ALL,
)
from dash.exceptions import PreventUpdate
from topology_graph.topology_graph import TopologyGraph
from components.topology_graph.modals import vertex_color_selector
from components.common.notification import notify


@callback(
    Output("vertex-colors-modal-button", "disabled"),
    Input("graph", "data"),
)
def enable_color_modal(graph_data):
    if graph_data and graph_data["vertex_type_colors"]:
        return False
    return True


@callback(
    Output("vertex-colors-modal", "opened", allow_duplicate=True),
    Output("vertex-colors-selector", "children", allow_duplicate=True),
    Input("vertex-colors-modal-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def open_color_modal(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return True, vertex_color_selector(graph)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input({"type": "vertex-color-input", "vertex_type": ALL}, "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def change_vertex_color(values, graph_data):
    # Only the input that changed is applied to the graph
    if not isinstance(ctx.triggered_id, dict):
        raise PreventUpdate
    vertex_type = ctx.triggered_id["vertex_type"]
    value = ctx.triggered[0]["value"] or ""
    try:
        # ColorInput uses format="rgb", e.g. "rgb(200, 0, 0)"
        color = [
            int(c)
            for c in value.removeprefix("rgb(").removesuffix(")").split(",")
        ]
    except ValueError:
        raise PreventUpdate
    if len(color) != 3 or graph_data["vertex_type_colors"].get(vertex_type) == color:
        raise PreventUpdate
    graph_patch = Patch()
    graph_patch["vertex_type_colors"][vertex_type] = color
    r, g, b = color
    return graph_patch, notify(
        f"Changed {vertex_type} color to rgb({r}, {g}, {b})", "success"
    )
