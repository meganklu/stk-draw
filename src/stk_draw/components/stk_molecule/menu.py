from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.menus import (
    display_style_menu,
    icon_bar_divider,
    icon_button,
    icon_tooltip,
    mask_icon,
)
from components.common.tooltip import with_tooltip
from components.stk_molecule.modals import mol_optimize_modal
from settings.molecule_display_styles import MOL_DISPLAY_STYLES
from stko_utils.registry import OPTIMIZATION_METHODS


# Molecule export formats: file extension -> label, for the rail's export
# molecules modal (components/shell/modals.py). The writers are MOL_WRITERS in
# callbacks/stk_molecule/export.py.
MOL_EXPORT_FORMATS = {
    "mol": "MDL V3000 MOL file (.mol)",
    "xyz": "XYZ file (.xyz)",
    "pdb": "PDB file (.pdb)",
}


OPTIMIZE_STAGE_LABELS = {
    "build": "While building (stk)",
    "molecule": "Built molecule (stko)",
}


def optimize_menu_items() -> list:
    """One item per registered optimization method, grouped by stage. Each
    opens the parameters modal (callbacks/stk_molecule/optimization.py)."""
    items = []
    for stage, label in OPTIMIZE_STAGE_LABELS.items():
        if items:
            items.append(dmc.MenuDivider())
        items.append(dmc.MenuLabel(label))
        items += [
            dmc.MenuItem(
                method.label,
                id={"type": "mol-optimize-method-button", "method": method.key},
                n_clicks=0,
            )
            for method in OPTIMIZATION_METHODS.values()
            if method.stage == stage
        ]
    return items


mol_optimize_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Optimize",
                id="mol-optimize-dropdown-button",
                rightSection=DashIconify(icon="tabler:chevron-down", width=16),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(optimize_menu_items()),
    ],
    id="mol-optimize-dropdown",
    # Keeps the items mounted for the pattern-matching callback that opens
    # the parameters modal
    keepMounted=True,
    position="bottom-start",
)

# TODO: reaction factory modal (add and edit reaction factories)
mol_add_reaction_factory_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Add reaction factory",
                id="mol-add-reaction-factory-dropdown-button",
                rightSection=DashIconify(icon="tabler:chevron-down", width=16),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Add generic reaction factory", id="mol-generic-reaction-factory-button", n_clicks=0),
                dmc.MenuItem("Add dative reaction factory", id="mol-dative-reaction-factory-button", n_clicks=0),
            ]
        ),
    ],
    id="mol-add-reaction-factory-dropdown",
    position="bottom-start",
)


# Toggle: its icon, color and tooltip are set in
# callbacks/stk_molecule/appearance.py
mol_show_hs_button = icon_tooltip(
    icon_button(
        "mol-show-hs-button",
        mask_icon("hydrogen.svg"),
        "Show hydrogens",
        variant="filled",
        **{"aria-pressed": "true"},
    ),
    "Hide hydrogens",
    id="mol-show-hs-tooltip",
)


mol_icon_bar = dmc.Group(
    [
        icon_tooltip(
            icon_button(
                "mol-add-to-bb-library-button",
                "tabler:library-plus",
                "Add to building block library",
                disabled=True,
            ),
            "Add to building block library",
        ),
        icon_bar_divider(),
        icon_tooltip(
            icon_button(
                "mol-reset-camera-button", "tabler:zoom-scan", "Fit to view"
            ),
            "Fit to view",
        ),
        mol_show_hs_button,
        display_style_menu(
            "mol",
            [
                dmc.MenuLabel("Style"),
                *(
                    dmc.MenuItem(
                        style["label"],
                        id={"type": "mol-display-style-button", "index": key},
                        n_clicks=0,
                    )
                    for key, style in MOL_DISPLAY_STYLES.items()
                ),
            ],
        ),
    ],
    gap="sm",
    wrap="nowrap",
    className="icon-bar",
)


mol_menu = html.Div(
    [
        dmc.Group(
            children=[
                dmc.Title("Molecule", order=3, className="menu-label"),
                mol_icon_bar,
            ],
            gap="sm",
            justify="space-between",
            mb="xs",
        ),
        dmc.Group(
            children=[
                with_tooltip(
                    mol_optimize_dropdown,
                    id="mol-optimize-tooltip",
                    label="Build molecule to optimize",
                ),
            ],
            gap="sm",
            className="menu-row",
        ),
        mol_optimize_modal,
    ]
)
