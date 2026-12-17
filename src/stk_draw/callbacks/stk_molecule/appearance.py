"""
stk Molecule Appearance Callbacks
=================================


Callbacks for the appearance of the stk molecule view: display style, tube and
sphere radii, and showing or hiding hydrogens. The building block view uses the
same settings.
"""

from dash import (
    callback,
    Input,
    Output,
    ctx,
    ALL,
)
from dash.exceptions import PreventUpdate
from callbacks.common.radius import radius_callbacks
from components.common.notification import notify
from settings.config import MOL_RADII
from settings.molecule_display_styles import MOL_DISPLAY_STYLES


@callback(
    Output("mol-tube-radius", "data", allow_duplicate=True),
    Output("mol-sphere-radius", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input({"type": "mol-display-style-button", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def set_display_style(n_clicks):
    # Ignore the initial render, where no button has been clicked
    if not ctx.triggered_id or not any(n_clicks):
        raise PreventUpdate
    style = MOL_DISPLAY_STYLES[ctx.triggered_id["index"]]
    return (
        style["tube"],
        style["sphere"],
        notify(
            f"Molecule display style set to {style['label'].lower()}",
            "success",
            duration=3000,
        ),
    )


@callback(
    Output("mol-show-hs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("mol-show-hs-button", "n_clicks"),
    prevent_initial_call=True,
)
def show_hs(n_clicks):
    return True, notify("Hydrogens shown", "success", duration=3000)


@callback(
    Output("mol-show-hs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("mol-hide-hs-button", "n_clicks"),
    prevent_initial_call=True,
)
def hide_hs(n_clicks):
    return False, notify("Hydrogens hidden", "success", duration=3000)


@callback(
    Output("mol-show-hs-button", "disabled"),
    Output("mol-hide-hs-button", "disabled"),
    Input("mol-show-hs", "data"),
)
def show_hs_buttons(show_hs):
    if show_hs:
        return True, False
    return False, True


radius_callbacks("mol", MOL_RADII)
