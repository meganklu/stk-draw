"""
Hotkey Callbacks
================


Binds the hotkeys in settings/hotkeys.py in the browser on load.
"""

from dash import clientside_callback, ClientsideFunction, Input


clientside_callback(
    ClientsideFunction(namespace="hotkeys", function_name="register"),
    Input("hotkeys", "data"),
)
