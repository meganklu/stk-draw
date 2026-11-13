"""
Notification Callbacks
======================


Callbacks for notifications shared by the whole app.
"""

from dash import (
    callback,
    clientside_callback,
    Input,
    Output,
    ClientsideFunction,
)
from components.common.notification import notify


clientside_callback(
    ClientsideFunction(namespace="notification", function_name="save_last_notification"),
    Output("last-notification", "data"),
    Input("notifications", "sendNotifications"),
    prevent_initial_call=True,
)


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("graphics-download", "data"),
    prevent_initial_call=True,
)
def export_graphics_message(export_data):
    if "_molecule.png" in export_data["filename"]:
        return notify(
            f"Exported stk molecule to file {export_data['filename']}",
            "success",
        )
    return notify(
        f"Exported topology graph to file {export_data['filename']}",
        "success",
    )
