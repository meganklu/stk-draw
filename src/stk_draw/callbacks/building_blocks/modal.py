"""
Building Blocks Modal Callbacks
===============================


Callbacks for opening the building blocks modal and switching its tabs.
"""

from dash import (
    callback,
    Input,
    Output,
)


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("bb-tabs", "value", allow_duplicate=True),
    Input("edit-bbs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_bbs_modal(n_clicks):
    return "building-blocks-modal", "view"


@callback(
    Output("building-block-card", "style"),
    Input("bb-tabs", "value"),
)
def show_bb_view(tab):
    return {"display": "none"} if tab == "edit-bb" else {}
