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

from components.common.icons import iconify_icon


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
    Output("sync-views-button", "disabled"),
    Input("graph-card", "data-status"),
    Input("mol-card", "data-status"),
)
def enable_sync_views_button(graph_card_color, mol_card_color):
    if graph_card_color == "primary" and mol_card_color == "primary":
        return False
    return True


@callback(
    Output("sync-views", "data"),
    Input("sync-views-button", "n_clicks"),
    State("sync-views", "data"),
    prevent_initial_call=True,
)
def toggle_sync_views(n_clicks, synced):
    return not synced


@callback(
    Output("sync-views-button", "children"),
    Output("sync-views-button", "variant"),
    Output("sync-views-button", "aria-pressed"),
    Output("sync-views-tooltip", "label"),
    Input("sync-views", "data"),
    Input("sync-views-button", "disabled"),
)
def show_sync_views(synced, disabled):
    """The button shows whether the views are synced, and its tooltip also
    what clicking it does."""
    if disabled:
        label = "Build molecule to sync views"
    elif synced:
        label = "Stop syncing views"
    else:
        label = "Sync views"
    return (
        iconify_icon("tabler:refresh" if synced else "tabler:refresh-off"),
        "filled" if synced else "subtle",
        "true" if synced else "false",
        label,
    )


clientside_callback(
    ClientsideFunction(namespace="camera", function_name="sync_cameras"),
    Input("sync-views", "data"),
    State("graph-view", "id"),
    State("mol-view", "id"),
    prevent_initial_call=True,
)
