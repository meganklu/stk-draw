from uuid import uuid4

import dash_mantine_components as dmc
from dash import Patch

COLORS = {"info": "blue", "success": "green", "warning": "yellow", "danger": "red"}


def notify(message: str, color: str = "info", duration: int | float = 6000):
    alerts = Patch()
    alerts.append(
        dmc.Alert(
            message,
            id={"type": "alert", "index": uuid4().hex},
            color=COLORS[color],
            withCloseButton=True,
            duration=duration,
            style={"whiteSpace": "pre-line"},
        )
    )
    return alerts


def loading(
    message: str, color: str = "info"
):  # TODO: use this when loading optimization
    id = {"type": "alert", "index": uuid4().hex}
    alerts = Patch()
    alerts.append(
        dmc.Alert(
            dmc.Group([dmc.Loader(size="xs"), message], gap="xs"),
            id=id,
            color=COLORS[color],
            style={"whiteSpace": "pre-line"},
        )
    )
    return alerts, id
