"""
Notification Callbacks
======================


Callbacks for notifications shared by the whole app.
"""

from dash import (
    clientside_callback,
    Input,
    Output,
    ClientsideFunction,
)


clientside_callback(
    ClientsideFunction(namespace="notification", function_name="save_last_notification"),
    Output("last-notification", "data"),
    Input("notifications", "sendNotifications"),
    prevent_initial_call=True,
)
