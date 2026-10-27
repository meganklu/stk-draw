"""
Building Blocks Callbacks
========================


Callbacks for editing and rendering the building blocks.

Sections:
    - Open and close modal
"""

# Open and close modal
from dash import (
    callback,
    clientside_callback,
    Input,
    Output,
    State,
    no_update,
    ClientsideFunction,
    Patch,
)
from dash.exceptions import PreventUpdate

@callback(
    Output("building-blocks-modal", "is_open", allow_duplicate=True),
    Output("bb-select", "options"),
    Output("bb-select", "value"),
    Input("open-bb-window-button", "n_clicks"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def open_bb_modal(n_clicks, bb_data):
    options = [
        {"label": bb["name"], "value": bb["mol"]}
        for bb in bb_data
    ]
    options.append({"label": "Add building block", "value": "", "disabled": True})
    if bb_data:
        return (
            True,
            options,
            bb_data[0]["mol"],
        )
    return True, no_update, no_update

@callback(
    Output("")
)
