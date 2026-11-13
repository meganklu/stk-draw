"""
View Callbacks
==============


Callbacks shared by all views: layout, sizes, cameras, selection,
notifications, and color mode.

Sections:
    - Layout
    - Tube radius
    - Sphere radius
    - Cameras
    - Selection
    - Notifications
    - Color mode
    - Navigation drawer
"""

import time

from dash import (
    callback,
    clientside_callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
    ClientsideFunction,
)
from dash.exceptions import PreventUpdate

from components.common.notification import notify
from settings.config import initial_tube_radius, initial_sphere_radius
from settings.atom_colors import LIGHT_BACKGROUND, DARK_BACKGROUND


# Layout
@callback(
    Output("cards-container", "sizes"),
    Output("view-container", "sizes"),
    Input("reset-window-layout-button", "n_clicks")
)
def reset_window_layout(n_clicks):
    return ["8rem", 100], [50, 50]


# Tube radius
@callback(
    Output("tube-radius", "data", allow_duplicate=True),
    Input("increase-tube-radius-button", "n_clicks"),
    State("tube-radius", "data"),
    prevent_initial_call=True,
)
def increase_tube_radius(n_clicks, tube_radius):
    return tube_radius + 0.01


@callback(
    Output("tube-radius", "data", allow_duplicate=True),
    Input("decrease-tube-radius-button", "n_clicks"),
    State("tube-radius", "data"),
    prevent_initial_call=True,
)
def decrease_tube_radius(n_clicks, tube_radius):
    if tube_radius > 0.01:
        return tube_radius - 0.01
    return no_update


@callback(
    Output("tube-radius", "data", allow_duplicate=True),
    Input("reset-tube-radius-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_tube_radius(n_clicks):
    return initial_tube_radius


@callback(
    Output("decrease-tube-radius-button", "disabled"),
    Input("tube-radius", "data"),
)
def enable_decrease_tube_radius(tube_radius):
    if tube_radius <= 0.01:
        return True
    return False


# Sphere radius
@callback(
    Output("sphere-radius", "data", allow_duplicate=True),
    Input("increase-sphere-radius-button", "n_clicks"),
    State("sphere-radius", "data"),
    prevent_initial_call=True,
)
def increase_sphere_radius(n_clicks, sphere_radius):
    return sphere_radius + 0.01


@callback(
    Output("sphere-radius", "data", allow_duplicate=True),
    Input("decrease-sphere-radius-button", "n_clicks"),
    State("sphere-radius", "data"),
    prevent_initial_call=True,
)
def decrease_sphere_radius(n_clicks, sphere_radius):
    if sphere_radius > 0.01:
        return sphere_radius - 0.01
    return no_update


@callback(
    Output("sphere-radius", "data", allow_duplicate=True),
    Input("reset-sphere-radius-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_sphere_radius(n_clicks):
    return initial_sphere_radius


@callback(
    Output("decrease-sphere-radius-button", "disabled"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
)
def enable_decrease_sphere_radius(tube_radius, sphere_radius):
    if sphere_radius <= tube_radius * 1.25:
        return True
    return False


# Cameras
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


# Notifications
clientside_callback(
    ClientsideFunction(namespace="notification", function_name="save_last_notification"),
    Output("last-notification", "data"),
    Input("notifications", "sendNotifications"),
    prevent_initial_call=True,
)


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("download-graphics", "data"),
    prevent_initial_call=True,
)
def export_graphics_message(export_data):
    if "_molecule.png" in export_data["filename"]:
        return notify(
            f"Exported stk molecule to file {export_data['filename']}",
            "success",
        )
    return notify(
        f"Exported topology graph to file {export_data['filename']}",
        "success",
    )


# Color mode
@callback(
    Output("topology-graph-view", "background"),
    Output("stk-molecule-view", "background"),
    Output("building-block-view", "background"),
    Output("topology-graph-view", "triggerRender"),
    Output("stk-molecule-view", "triggerRender"),
    Output("building-block-view", "triggerRender"),
    Input("color-mode-toggle", "computedColorScheme"),
)
def change_view_color_mode(color_mode):
    background = LIGHT_BACKGROUND if color_mode == "light" else DARK_BACKGROUND
    color = [c / 255 for c in background]
    # Force render to change background color
    render = time.time()
    return color, color, color, render, render, render


# Navigation drawer
@callback(
    Output("nav-drawer", "opened"),
    Output("nav-drawer-burger-button", "opened"),
    Input("nav-drawer", "opened"),
    Input("nav-drawer-burger-button", "opened"),
)
def open_nav_drawer(drawer_opened, button_opened):
    opened = drawer_opened if ctx.triggered_id == "nav-drawer" else button_opened
    return opened, opened
