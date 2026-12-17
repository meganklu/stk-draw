"""
stk Molecule Appearance Callbacks
=================================


Callbacks for the appearance of the stk molecule view: tube and sphere radii,
and showing or hiding hydrogens. The building block view uses the same settings.
"""

from dash import (
    callback,
    Input,
    Output,
)
from callbacks.common.radius import radius_callbacks
from settings.config import MOL_RADII


radius_callbacks("mol", MOL_RADII)


@callback(
    Output("mol-show-hs", "data", allow_duplicate=True),
    Input("mol-show-hs-button", "n_clicks"),
    prevent_initial_call=True,
)
def show_hs(n_clicks):
    return True


@callback(
    Output("mol-show-hs", "data", allow_duplicate=True),
    Input("mol-hide-hs-button", "n_clicks"),
    prevent_initial_call=True,
)
def hide_hs(n_clicks):
    return False


@callback(
    Output("mol-show-hs-button", "disabled"),
    Output("mol-hide-hs-button", "disabled"),
    Input("mol-show-hs", "data"),
)
def show_hs_buttons(show_hs):
    if show_hs:
        return True, False
    return False, True
