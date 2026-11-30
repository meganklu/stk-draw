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
    Output("bb-modal-select", "data"),
    Output("bb-menu-select", "data"),
    Input("bbs", "data"),
)
def change_bb_options(bb_data):
    if bb_data:
        options = [{"label": bb["name"], "value": str(i)} for i, bb in enumerate(bb_data)]
        return options, options
    return [], []


@callback(
    Output("bb-selected", "data", allow_duplicate=True),
    Output("bb-modal-select", "value"),
    Output("bb-menu-select", "value"),
    Input("bb-selected", "data"),
    Input("bb-modal-select", "value"),
    Input("bb-menu-select", "value"),
    prevent_initial_call=True,
)
def sync_bb_select(selected, modal_selected, menu_selected):
    if ctx.triggered_id == "bb-modal-select":
        selected = modal_selected
    elif ctx.triggered_id == "bb-menu-select":
        selected = menu_selected
    return selected, selected, selected
