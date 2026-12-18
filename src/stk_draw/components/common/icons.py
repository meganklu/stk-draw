"""Icons and icon buttons for the rail and the cards' icon bars."""

from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify


# Size of the icons on the rail and the cards' icon bars
ICON_SIZE = 30


def iconify_icon(icon: str):
    """A Tabler (or other Iconify) icon for an icon button."""
    return DashIconify(icon=icon, width=ICON_SIZE)


def mask_icon(path: str):
    """An icon from an SVG in assets/icons (for icons Iconify doesn't have),
    drawn in the text color like the Iconify icons (styles.css)."""
    return html.Span(
        className="mask-icon",
        style={
            "--icon": f"url(/assets/icons/{path})",
            "width": ICON_SIZE,
            "height": ICON_SIZE,
        },
    )


def icon_button(
    id: str, icon, label: str, size: str = "lg", variant: str = "subtle", **kwargs
):
    """Icon-only button named ``label`` for screen readers. ``icon`` is an
    Iconify name or an icon component; ``kwargs`` go to ``dmc.ActionIcon``."""
    return dmc.ActionIcon(
        iconify_icon(icon) if isinstance(icon, str) else icon,
        id=id,
        n_clicks=0,
        variant=variant,
        size=size,
        **{"aria-label": label},
        **kwargs,
    )


def icon_tooltip(child, label, id: str | None = None):
    """Tooltip for an icon button (or a menu's target) that names it, and can
    show while it is disabled. ``label`` may hold components (e.g., a hotkey)."""
    kwargs = {"id": id} if id else {}
    return dmc.Tooltip(
        child,
        label=label,
        withArrow=True,
        boxWrapperProps={"className": "tooltip-wrapper"},
        **kwargs,
    )


def icon_bar_divider():
    """Line between groups of a card's icon bar."""
    return html.Div(className="icon-bar-divider")
