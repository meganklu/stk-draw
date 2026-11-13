"""
Camera Callbacks
================


Callbacks for resetting and syncing the view cameras.
"""

from dash import (
    callback,
    clientside_callback,
    Input,
    Output,
    State,
    ClientsideFunction,
)


# Reset buttons reset in the browser so synced views follow; resets after a
# rebuild use triggerResetCamera and don't move the other view
clientside_callback(
    ClientsideFunction(namespace="camera", function_name="reset_camera"),
    Input("reset-graph-camera-button", "n_clicks"),
    State("topology-graph-view", "id"),
    prevent_initial_call=True,
)


clientside_callback(
    ClientsideFunction(namespace="camera", function_name="reset_camera"),
    Input("reset-mol-camera-button", "n_clicks"),
    State("stk-molecule-view", "id"),
    prevent_initial_call=True,
)


@callback(
    Output("reset-graph-camera-button", "n_clicks", allow_duplicate=True),
    Output("reset-mol-camera-button", "n_clicks", allow_duplicate=True),
    Input("reset-cameras-button", "n_clicks"),
    State("reset-graph-camera-button", "n_clicks"),
    State("reset-mol-camera-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_cameras(cameras_n_clicks, graph_n_clicks, mol_n_clicks):
    return graph_n_clicks + 1, mol_n_clicks + 1


@callback(
    Output("sync-views-switch", "disabled"),
    Input("topology-graph-card", "data-status"),
    Input("stk-molecule-card", "data-status"),
)
def enable_sync_views_switch(graph_card_color, mol_card_color):
    if graph_card_color == "primary" and mol_card_color == "primary":
        return False
    return True


clientside_callback(
    ClientsideFunction(namespace="camera", function_name="sync_cameras"),
    Input("sync-views-switch", "checked"),
    State("topology-graph-view", "id"),
    State("stk-molecule-view", "id"),
    prevent_initial_call=True,
)
