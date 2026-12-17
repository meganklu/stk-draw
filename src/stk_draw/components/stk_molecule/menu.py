from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.menus import (
    dropdown_target,
    radius_menu_items,
    submenu_target,
)
from components.common.tooltip import with_tooltip
from components.stk_molecule.modals import mol_optimize_modal
from settings.molecule_display_styles import MOL_DISPLAY_STYLES
from stko_utils.registry import OPTIMIZATION_METHODS


# Molecule export formats: file extension -> menu label.
# The extension is the button's pattern-matching index; the callback in
# callbacks/stk_molecule/export.py maps it to an stk writer.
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


# Kept outside the menus, which can unmount their contents when closed
mol_downloads = html.Div(
    [
        dcc.Download(id="mol-file-download"),
        dcc.Download(id="mol-png-download"),
    ]
)


mol_file_dropdown = dmc.Menu(
    [
        dropdown_target("File", "mol-file-dropdown-button"),
        dmc.MenuDropdown(
            [
                dmc.MenuItem(
                    "Add to building block library",
                    id="mol-add-to-bb-library-button",
                    n_clicks=0,
                    disabled=True,
                ),
                dmc.MenuDivider(),
                dmc.MenuLabel("Export"),
                *(
                    dmc.MenuItem(
                        label,
                        id={"type": "mol-export-button", "index": extension},
                        n_clicks=0,
                    )
                    for extension, label in MOL_EXPORT_FORMATS.items()
                ),
                dmc.MenuItem("Image (.png)", id="mol-export-png-button", n_clicks=0),
            ]
        ),
    ],
    id="mol-file-dropdown",
    # Keeps the items mounted for the callbacks that disable them
    keepMounted=True,
    position="bottom-start",
)


mol_view_dropdown = dmc.Menu(
    [
        dropdown_target("View", "mol-view-dropdown-button"),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Reset camera", id="mol-reset-camera-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.SubMenu(
                    [
                        submenu_target("Appearance"),
                        dmc.SubMenuDropdown(
                            [
                                dmc.MenuLabel("Molecule display style"),
                                *(
                                    dmc.MenuItem(
                                        style["label"],
                                        id={"type": "mol-display-style-button", "index": key},
                                        n_clicks=0,
                                    )
                                    for key, style in MOL_DISPLAY_STYLES.items()
                                ),
                                dmc.MenuDivider(),
                                dmc.MenuLabel("Atoms"),
                                dmc.MenuItem(
                                    "Show hydrogens",
                                    id="mol-show-hs-button",
                                    n_clicks=0,
                                    disabled=True,
                                ),
                                dmc.MenuItem(
                                    "Hide hydrogens",
                                    id="mol-hide-hs-button",
                                    n_clicks=0,
                                    disabled=False,
                                ),
                                dmc.MenuDivider(),
                                *radius_menu_items("mol"),
                            ]
                        ),
                    ],
                    id="mol-appearance-dropdown",
                ),
            ]
        ),
    ],
    id="mol-view-dropdown",
    # Keeps the items mounted for the callbacks that disable them
    keepMounted=True,
    position="bottom-start",
)


mol_menu = html.Div(
    [
        dmc.Group(
            children=[
                dmc.Title("Molecule", order=3, className="menu-label"),
                dmc.Group([mol_file_dropdown, mol_view_dropdown], gap=0),
            ],
            gap="sm",
            mb="xs",
        ),
        mol_downloads,
        dmc.Group(
            children=[
                dmc.Switch(
                    id="sync-views-switch",
                    label="Sync views",
                    size="md",
                    withThumbIndicator=False,
                    checked=False,
                    className="menu-label",
                ),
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
