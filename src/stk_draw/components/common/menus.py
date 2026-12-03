"""Building blocks shared by the card menus' dropdowns."""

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
