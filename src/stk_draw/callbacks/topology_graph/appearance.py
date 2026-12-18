"""
Topology Graph Appearance Callbacks
===================================


Callbacks for the appearance of the topology graph view: tube and sphere
radii, vertex type colors, and building block assignment colors.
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
from components.topology_graph.modals import (
    graph_vertex_color_inputs,
    graph_bb_color_inputs,
)
from stk_utils.building_blocks import bb_colors
from components.common.notification import notify, update_notification
from settings.config import GRAPH_RADII
from utils.text import class_name_text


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
    Output("graph-vertex-colors-modal", "opened"),
    Output("graph-vertex-colors-modal", "children"),
    Output("graph-colors-popover", "opened", allow_duplicate=True),
    Input("graph-vertex-colors-modal-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def open_color_modal(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return True, graph_vertex_color_inputs(graph), False


def parse_rgb(value):
    """
    Parse a ColorInput value (format="rgb", e.g. "rgb(200, 0, 0)").

    Returns:
        [r, g, b], or None if the value is not a complete rgb color.
    """
    try:
        color = [
            int(c)
            for c in (value or "").removeprefix("rgb(").removesuffix(")").split(",")
        ]
    except ValueError:
        return None
    return color if len(color) == 3 else None


def color_notification(prefix, color, last_notification):
    """
    Notify that a color changed to color. While the user is still picking a
    color for the same item (same prefix), update the open notification
    instead of stacking a new one per change.
    """
    r, g, b = color
    message = f"{prefix}rgb({r}, {g}, {b})"
    if last_notification and last_notification["message"].startswith(prefix):
        return update_notification(
            notification=last_notification, message=message, color="success"
        )
    return notify(message, "success", duration=3000)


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
    color = parse_rgb(ctx.triggered[0]["value"])
    if color is None or graph_data["vertex_type_colors"].get(vertex_type) == color:
        raise PreventUpdate
    graph_patch = Patch()
    graph_patch["vertex_type_colors"][vertex_type] = color
    return graph_patch, color_notification(
        f"Changed {class_name_text(vertex_type, capitalize=False)} color to ", color, last_notification
    )


@callback(
    Output("graph-bb-colors-modal", "opened"),
    Output("graph-bb-colors-modal", "children"),
    Output("graph-colors-popover", "opened", allow_duplicate=True),
    Input("graph-bb-assignment-colors-modal-button", "n_clicks"),
    State("bbs", "data"),
    State("bb-colors", "data"),
    State("bb-unassigned-color", "data"),
    prevent_initial_call=True,
)
def open_bb_color_modal(n_clicks, bb_data, color_data, unassigned_color):
    return (
        True,
        graph_bb_color_inputs(bb_colors(bb_data, color_data, unassigned_color)),
        False,
    )


@callback(
    Output("bb-colors", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input({"type": "graph-bb-color-input", "bb": ALL}, "value"),
    State("bbs", "data"),
    State("bb-colors", "data"),
    State("last-notification", "data"),
    prevent_initial_call=True,
)
def change_bb_color(values, bb_data, color_data, last_notification):
    # Only the input that changed is applied
    if not isinstance(ctx.triggered_id, dict):
        raise PreventUpdate
    name = ctx.triggered_id["bb"]
    color = parse_rgb(ctx.triggered[0]["value"])
    if color is None or bb_colors(bb_data, color_data).get(name) == color:
        raise PreventUpdate
    colors_patch = Patch()
    colors_patch[name] = color
    return colors_patch, color_notification(
        f"Changed building block {name} color to ", color, last_notification
    )


@callback(
    Output("bb-unassigned-color", "data"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input({"type": "graph-bb-unassigned-color-input", "index": ALL}, "value"),
    State("bb-unassigned-color", "data"),
    State("last-notification", "data"),
    prevent_initial_call=True,
)
def change_unassigned_color(values, unassigned_color, last_notification):
    if not isinstance(ctx.triggered_id, dict):
        raise PreventUpdate
    color = parse_rgb(ctx.triggered[0]["value"])
    if color is None or color == bb_colors([], None, unassigned_color)[None]:
        raise PreventUpdate
    return color, color_notification(
        "Changed unassigned vertex color to ", color, last_notification
    )
