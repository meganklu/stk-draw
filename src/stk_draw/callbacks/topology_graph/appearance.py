"""
Topology Graph Appearance Callbacks
===================================


Callbacks for the appearance of the topology graph view: tube and sphere
radii, and vertex type colors.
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
from callbacks.common.radius import radius_callbacks
from components.topology_graph.modals import graph_vertex_color_inputs
from components.common.notification import notify, update_notification
from settings.config import GRAPH_RADII


radius_callbacks("graph", GRAPH_RADII)


@callback(
    Output("graph-vertex-colors-modal-button", "disabled"),
    Input("graph", "data"),
)
def enable_color_modal(graph_data):
    if graph_data and graph_data["vertex_type_colors"]:
        return False
    return True


@callback(
    Output("graph-vertex-colors-modal", "opened", allow_duplicate=True),
    Output("graph-vertex-colors-selector", "children", allow_duplicate=True),
    Input("graph-vertex-colors-modal-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def open_color_modal(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return True, graph_vertex_color_inputs(graph)


@callback(
    Output("graph", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input({"type": "graph-vertex-color-input", "vertex_type": ALL}, "value"),
    State("graph", "data"),
    State("last-notification", "data"),
    prevent_initial_call=True,
)
def change_vertex_color(values, graph_data, last_notification):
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
    prefix = f"Changed {vertex_type} color to "
    message = f"{prefix}rgb({r}, {g}, {b})"
    # While the user is still picking a color for the same vertex type, update
    # the open notification instead of stacking a new one per change
    if last_notification and last_notification["message"].startswith(prefix):
        notification = update_notification(
            notification=last_notification, message=message, color="success"
        )
    else:
        notification = notify(message, "success")
    return graph_patch, notification
