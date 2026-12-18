"""Components of card menus' dropdowns."""

from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify


def dropdown_target(label: str, id: str):
    """Subtle button that opens a card menu's ``dmc.Menu``."""
    return dmc.MenuTarget(
        dmc.Button(
            label,
            id=id,
            variant="transparent",
            rightSection=DashIconify(icon="tabler:chevron-down", width=16),
        ),
    )


def submenu_target(label: str):
    """Menu item that opens a ``dmc.SubMenu``."""
    return dmc.SubMenuTarget(
        dmc.SubMenuItem(
            label,
            rightSection=DashIconify(icon="tabler:chevron-right", width=16),
        )
    )


def radius_menu_items(prefix: str) -> list:
    """Increase, decrease and reset items for a view's tube and sphere radii.

    Their callbacks are registered by ``callbacks.common.radius``.
    """
    items = []
    for kind, label in (("tube", "Tube radius"), ("sphere", "Sphere radius")):
        if items:
            items.append(dmc.MenuDivider())
        items += [
            dmc.MenuLabel(label),
            dmc.MenuItem(
                "Increase",
                id=f"{prefix}-increase-{kind}-radius-button",
                n_clicks=0,
                closeMenuOnClick=False,
            ),
            dmc.MenuItem(
                "Decrease",
                id=f"{prefix}-decrease-{kind}-radius-button",
                n_clicks=0,
                closeMenuOnClick=False,
            ),
            dmc.MenuItem(
                "Reset",
                id=f"{prefix}-reset-{kind}-radius-button",
                n_clicks=0,
            ),
        ]
    return items


# Icon bars at the top right of the cards (see components/topology_graph/menu.py)
CARD_ICON_SIZE = 30


def card_icon(icon: str):
    """A Tabler (or other Iconify) icon for a card's icon bar."""
    return DashIconify(icon=icon, width=CARD_ICON_SIZE)


def icon_button(id: str, icon, label: str, size: str = "lg", **kwargs):
    """Icon-only button named ``label`` for screen readers. ``icon`` is an
    Iconify name or an icon component; ``kwargs`` go to ``dmc.ActionIcon``."""
    return dmc.ActionIcon(
        card_icon(icon) if isinstance(icon, str) else icon,
        id=id,
        n_clicks=0,
        variant="subtle",
        size=size,
        **{"aria-label": label},
        **kwargs,
    )


def icon_tooltip(child, label, id: str | None = None):
    """Tooltip for an icon button (or a menu's target) that names it, and can
    show while it is disabled. ``label`` may hold components, e.g. a hotkey."""
    kwargs = {"id": id} if id else {}
    return dmc.Tooltip(
        child,
        label=label,
        withArrow=True,
        boxWrapperProps={"className": "tooltip-wrapper"},
        **kwargs,
    )


def icon_bar_divider():
    """Line between groups of a card's icon bar"""
    return html.Div(className="icon-bar-divider")
