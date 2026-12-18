"""Components of the cards' menus (e.g., their display style menus)."""

import dash_mantine_components as dmc

from components.common.icons import icon_button, icon_tooltip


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


def display_style_menu(prefix: str, style_items: list | None = None):
    """A card's display style menu: optional style presets (``style_items``),
    then the tube and sphere radius items."""
    items = radius_menu_items(prefix)
    if style_items:
        items = [*style_items, dmc.MenuDivider(), *items]
    return dmc.Menu(
        [
            dmc.MenuTarget(
                icon_tooltip(
                    icon_button(
                        f"{prefix}-display-style-menu-button",
                        "tabler:adjustments-horizontal",
                        "Display style",
                    ),
                    "Display style",
                ),
            ),
            dmc.MenuDropdown(items),
        ],
        id=f"{prefix}-display-style-menu",
        position="bottom-end",
    )
