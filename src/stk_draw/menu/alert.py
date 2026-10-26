from uuid import uuid4

import dash_bootstrap_components as dbc
from dash import Patch

def notify(
    message: str,
    color: str = "info",
    duration: int | float = 5000
):
    alerts = Patch()
    alerts.append(
        dbc.Alert(
            message,
            id={"type": "alert", "index": uuid4().hex, "duration": duration},
            color=color,
            dismissable=True,
            fade=True,
            style={"whiteSpace": "pre-line", "marginBottom": 0},
        )
    )
    return alerts

def loading(message: str, color: str = "info"): # TODO: use this when loading optimization
    id = {"type": "alert", "index": uuid4().hex, "duration": None}
    alerts = Patch()
    alerts.append(
        dbc.Alert(
            [dbc.Spinner(), " ", message],
            id=id,
            color=color,
            fade=True,
            style={"whiteSpace": "pre-line", "marginBottom": 0},
        )
    )
    return alerts, id
