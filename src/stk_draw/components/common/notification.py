from uuid import uuid4

import dash_mantine_components as dmc
from dash_iconify import DashIconify

COLORS = {"info": "blue", "success": "green", "warning": "yellow", "danger": "red"}
ICONS = {
    "info": "tabler:info-circle-filled",
    "success": "tabler:circle-check-filled",
    "warning": "tabler:alert-triangle-filled",
    "danger": "tabler:alert-octagon-filled",
}


def notification_icon(color: str):
    return DashIconify(icon=ICONS[color], width=32)


def alert(message, color: str = "info"):
    """Alert with the same colors and icons as the notifications for showing a
    message in the layout for as long as it applies. ``message`` may be a
    component."""
    return dmc.Alert(
        message,
        icon=notification_icon(color),
        color=COLORS[color],
        variant="light",
        style={"whiteSpace": "pre-line"},
    )


def notify(message, color: str = "info", duration: int | float = 6000):
    """Show a notification. ``message`` may be a component (e.g., text with
    italics)."""
    return [
        {
            "action": "show",
            "id": uuid4().hex,
            "message": message,
            "color": COLORS[color],
            "icon": notification_icon(color),
            "autoClose": duration,
            "style": {"whiteSpace": "pre-line"},
        }
    ]


def update_notification(
    notification: dict,
    message: str,
    color: str = "info",
    duration: bool | int | float = 6000,
    loading: bool = False,
):
    """Update an already shown notification (e.g. the `last-notification` store)
    in place, keeping its id and restarting its auto-close timer."""
    # Mantine only restarts the auto-close timer when the autoClose value
    # changes, so nudge it by 1ms if it matches the current one
    if (
        isinstance(duration, (int, float))
        and not isinstance(duration, bool)
        and notification.get("autoClose") == duration
    ):
        duration += 1
    return [
        {
            **notification,
            "action": "update",
            "message": message,
            "color": COLORS[color],
            # The spinner takes the icon's place while loading
            "icon": None if loading else notification_icon(color),
            "autoClose": duration,
            "loading": loading,
        }
    ]


def loading(message: str, color: str = "info"):
    """Show a notification with a spinner that stays open until it is
    updated with `finish_loading`.

    Returns the notifications to send and the notification itself, to pass
    to `finish_loading` later."""
    notification = {
        "action": "show",
        "id": uuid4().hex,
        "message": message,
        "color": COLORS[color],
        "loading": True,
        "autoClose": False,
        "style": {"whiteSpace": "pre-line"},
    }
    return [notification], notification


def finish_loading(
    notification: dict, message: str, color: str = "success"
):
    """Replace a `loading` notification's spinner with the icon for `color`:
    3 s for success, 6 s for anything else (warnings and errors)."""
    return update_notification(
        notification,
        message,
        color=color,
        duration=3000 if color == "success" else 6000,
    )
