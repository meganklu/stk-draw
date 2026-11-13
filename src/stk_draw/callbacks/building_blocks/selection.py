"""
Building Block Selection Callbacks
==================================


Callbacks for selecting the current building block.
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
)


@callback(
    Output("bb-select", "data"),
    Output("menu-bb-select", "data"),
    Input("building-blocks", "data"),
)
def change_bb_options(bb_data):
    if bb_data:
        options = [{"label": bb["name"], "value": str(i)} for i, bb in enumerate(bb_data)]
        return options, options
    return [], []


@callback(
    Output("selected-bb", "data", allow_duplicate=True),
    Output("bb-select", "value"),
    Output("menu-bb-select", "value"),
    Input("selected-bb", "data"),
    Input("bb-select", "value"),
    Input("menu-bb-select", "value"),
    prevent_initial_call=True,
)
def sync_bb_select(selected, modal_selected, menu_selected):
    if ctx.triggered_id == "bb-select":
        selected = modal_selected
    elif ctx.triggered_id == "menu-bb-select":
        selected = menu_selected
    return selected, selected, selected
