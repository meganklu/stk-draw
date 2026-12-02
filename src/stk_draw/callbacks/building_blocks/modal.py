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


# The view card is shown or hidden with the building block source
# (see edit.show_bb_source)
