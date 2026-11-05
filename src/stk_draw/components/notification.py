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
