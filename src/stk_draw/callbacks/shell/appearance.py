"""
Appearance Callbacks
====================


Callbacks for the tube and sphere radii of the views.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
)
from settings.config import initial_tube_radius, initial_sphere_radius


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
