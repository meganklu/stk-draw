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
    Input("graph-reset-camera-button", "n_clicks"),
    State("graph-view", "id"),
    prevent_initial_call=True,
)


clientside_callback(
    ClientsideFunction(namespace="camera", function_name="reset_camera"),
    Input("mol-reset-camera-button", "n_clicks"),
    State("mol-view", "id"),
    prevent_initial_call=True,
)


# Showing hydrogens keeps the camera but can extend past its clipping planes
for prefix in ("mol", "bb"):
    clientside_callback(
        ClientsideFunction(namespace="camera", function_name="update_clipping_range"),
        Input(f"{prefix}-bonds-mesh", "state"),
        Input(f"{prefix}-atoms-mesh", "state"),
        State(f"{prefix}-view", "id"),
        prevent_initial_call=True,
    )


@callback(
    Output("sync-views-switch", "disabled"),
    Input("graph-card", "data-status"),
    Input("mol-card", "data-status"),
)
def enable_sync_views_switch(graph_card_color, mol_card_color):
    if graph_card_color == "primary" and mol_card_color == "primary":
        return False
    return True


clientside_callback(
    ClientsideFunction(namespace="camera", function_name="sync_cameras"),
    Input("sync-views-switch", "checked"),
    State("graph-view", "id"),
    State("mol-view", "id"),
    prevent_initial_call=True,
)
