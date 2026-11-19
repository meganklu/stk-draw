"""
Vertices Callbacks
===========================


Callbacks for assigning vertices to building blocks.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
    Patch,
    ALL,
)
from components.common.notification import notify


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-assign-vertices-button", "n_clicks"),
    State("graph-selected-vertices", "data"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def bb_assign_vertices(n_clicks, selected_vertices, selected_bb, bb_data):
    bb_patch = Patch()
    bb_patch[int(selected_bb)]["vertices"].extend(selected_vertices)
    return bb_patch, notify(f"Assigned vertices {selected_vertices} to building block {bb_data[int(selected_bb)]["name"]}", "success")


@callback(
    Output("graph-selected-vertices", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("bb-show-vertices-button", "n_clicks"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def bb_show_assigned_vertices(n_clicks, selected_bb, bb_data):
    vertices = bb_data[int(selected_bb)]["vertices"]
    return (
        vertices,
        notify(f"Highlighted assigned vertices {vertices} for building block {bb_data[int(selected_bb)]["name"]}", "info"),
    )


@callback(
    Output("bb-show-vertices-button", "disabled"),
    Input("bb-selected", "data"),
)
def enable_bb_show_vertices_button(selected_bb):
    return not selected_bb


@callback(
    Output("bb-assign-vertices-button", "disabled"),
    Output("bb-assign-vertices-tooltip", "label"),
    Input("bb-selected", "data"),
    Input("graph-selected-vertices", "data"),
)
def enable_bb_assign_vertices_button(selected_bb, selected_vertices):
    if selected_bb and selected_vertices:
        return False, no_update
    if selected_bb and not selected_vertices:
        return True, "Select vertices to assign"
    if not selected_bb and selected_vertices:
        return True, "Select building block to assign"
    return True, "Select building block and vertices to assign"


@callback(
    Output("bb-show-vertices-tooltip", "disabled"),
    Output("bb-assign-vertices-tooltip", "disabled"),
    Input("bb-show-vertices-button", "disabled"),
    Input("bb-assign-vertices-button", "disabled"),
)
def enable_bb_vertices_tooltips(*disabled):
    return [not d for d in disabled]
