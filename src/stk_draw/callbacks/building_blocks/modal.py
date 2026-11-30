"""
Building Blocks Modal Callbacks
===============================


Callbacks for opening the main building blocks modal and switching its tabs.
"""

from dash import (
    callback,
    Input,
    Output,
)


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("bb-tabs", "value", allow_duplicate=True),
    Input("bb-modal-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_bbs_modal(n_clicks):
    return "bb-modal", "view"


@callback(
    Output("bb-view-card", "style"),
    Input("bb-tabs", "value"),
)
def show_bb_view(tab):
    return {"display": "none"} if tab == "edit-bb" else {}
