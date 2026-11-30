from uuid import uuid4

COLORS = {"info": "blue", "success": "green", "warning": "yellow", "danger": "red"}


def notify(message: str, color: str = "info", duration: int | float = 6000):
    return [
        {
            "action": "show",
            "id": uuid4().hex,
            "message": message,
            "color": COLORS[color],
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
            "autoClose": duration,
            "loading": loading,
        }
    ]


def loading(
    message: str, color: str = "info"
):  # TODO: use this when loading optimization
    id = uuid4().hex
    return [
        {
            "action": "show",
            "id": id,
            "message": message,
            "color": COLORS[color],
            "loading": True,
            "autoClose": False,
            "style": {"whiteSpace": "pre-line"},
        }
    ], id
