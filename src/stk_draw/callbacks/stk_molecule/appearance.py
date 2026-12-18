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
    State,
    ctx,
    ALL,
)
from dash.exceptions import PreventUpdate
from callbacks.common.radius import radius_callbacks
from components.common.menus import mask_icon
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
    State("mol-show-hs", "data"),
    prevent_initial_call=True,
)
def toggle_hs(n_clicks, show_hs):
    show_hs = not show_hs
    return show_hs, notify(
        "Hydrogens shown" if show_hs else "Hydrogens hidden",
        "success",
        duration=3000,
    )


@callback(
    Output("mol-show-hs-button", "children"),
    Output("mol-show-hs-button", "variant"),
    Output("mol-show-hs-button", "aria-pressed"),
    Output("mol-show-hs-tooltip", "label"),
    Input("mol-show-hs", "data"),
)
def show_hs_button(show_hs):
    """The button is filled while hydrogens are shown, and its tooltip says
    what clicking it does."""
    return (
        mask_icon("hydrogen.svg" if show_hs else "hydrogen-off.svg"),
        "filled" if show_hs else "subtle",
        "true" if show_hs else "false",
        "Hide hydrogens" if show_hs else "Show hydrogens",
    )


radius_callbacks("mol", MOL_RADII)
