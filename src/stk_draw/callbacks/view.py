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
"""

import time

from dash import (
    callback,
    clientside_callback,
    Input,
    Output,
    State,
    no_update,
    ClientsideFunction,
)

from components.notification import notify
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


# Selection
@callback(
    Output("select-multiple", "children", allow_duplicate=True),
    Input("select-multiple", "n_clicks"),
    State("select-multiple", "children"),
    prevent_initial_call=True,
)
def toggle_select_multiple(n_clicks, state):
    if state == "Enable select multiple":
        return "Disable select multiple"
    return "Enable select multiple"


@callback(
    Output("select-multiple", "children", allow_duplicate=True),
    Input("key-listener", "n_events"),
    State("key-listener", "event"),
    prevent_initial_call=True,
)
def toggle_select_multiple_shift(n_events, event):
    if not event or event.get("key") != "Shift":
        return no_update

    event_type = event.get("type")
    if event_type == "keydown":
        return "Disable select multiple"
    return "Enable select multiple"


@callback(
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edges", "data", allow_duplicate=True),
    Output("selected-atoms", "data", allow_duplicate=True),
    Output("selected-bonds", "data", allow_duplicate=True),
    Input("deselect-button", "n_clicks"),
    prevent_initial_call=True,
)
def deselect(n_clicks):
    return None, None, None, None


@callback(
    Output("deselect-button", "disabled"),
    Input("selected-vertices", "data"),
    Input("selected-edges", "data"),
    Input("selected-atoms", "data"),
    Input("selected-bonds", "data"),
)
def enable_deselect_button(
    selected_vertices, selected_edges, selected_atoms, selected_bonds
):
    if selected_vertices or selected_edges or selected_atoms or selected_bonds:
        return False
    return True


@callback(
    Output("deselect-tooltip", "disabled"),
    Input("deselect-button", "disabled"),
)
def enable_deselect_tooltip(disabled):
    return not disabled


# Notifications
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
clientside_callback(
    ClientsideFunction(namespace="color", function_name="change_color_mode"),
    Input("color-mode-switch", "checked"),
)


@callback(
    Output("topology-graph-view", "background"),
    Output("stk-molecule-view", "background"),
    Output("building-block-view", "background"),
    Output("functional-group-view", "background"),
    Output("topology-graph-view", "triggerRender"),
    Output("stk-molecule-view", "triggerRender"),
    Output("building-block-view", "triggerRender"),
    Output("functional-group-view", "triggerRender"),
    Input("color-mode-switch", "checked"),
)
def change_view_color_mode(switch):
    background = LIGHT_BACKGROUND if switch else DARK_BACKGROUND
    color = [c / 255 for c in background]
    # Force render to change background color
    render = time.time()
    return color, color, color, color, render, render, render, render
