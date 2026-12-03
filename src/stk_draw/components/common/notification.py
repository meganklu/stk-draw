from uuid import uuid4

from dash_iconify import DashIconify

COLORS = {"info": "blue", "success": "green", "warning": "yellow", "danger": "red"}
ICONS = {
    "info": "radix-icons:info-circled",
    "success": "radix-icons:check-circled",
    "warning": "radix-icons:exclamation-triangle",
    "danger": "radix-icons:exclamation-circled",
}


def notification_icon(color: str):
    return DashIconify(icon=ICONS[color], width=18)


def notify(message: str, color: str = "info", duration: int | float = 6000):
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
