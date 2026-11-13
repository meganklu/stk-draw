from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.tooltip import with_tooltip


# Molecule export formats: file extension -> menu label.
# The extension is the button's pattern-matching index; the callback in
# callbacks/stk_molecule.py maps it to an stk writer.
MOL_EXPORT_FORMATS = {
    "mol": "MDL V3000 MOL file (.mol)",
    "xyz": "XYZ file (.xyz)",
    "pdb": "PDB file (.pdb)",
}


optimize_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Optimize",
                id="optimize-dropdown-button",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Collapser", id="collapser-button", n_clicks=0),
                dmc.MenuItem("MCHammer", id="mchammer-button", n_clicks=0),
                dmc.MenuItem("GFN-FF", id="gfnff-button", n_clicks=0),
            ]
        ),
    ],
    id="optimize-dropdown",
    position="bottom-start",
)

# TODO: reaction factory modal (add and edit reaction factories)
add_reaction_factory_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Add reaction factory",
                id="add-reaction-factory-button",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Add generic reaction factory", id="generic-reaction-factory-button", n_clicks=0),
                dmc.MenuItem("Add dative reaction factory", id="dative-reaction-factory-button", n_clicks=0),
            ]
        ),
    ],
    id="add-reaction-factory-dropdown",
    position="bottom-start",
)


mol_menu = dmc.Group(
    children=[
        html.Div("Molecule", className="menu-label"),
        dmc.Switch(
            id="sync-views-switch",
            label="Sync views",
            size="md",
            withThumbIndicator=False,
            checked=False,
            className="menu-label",
        ),
        with_tooltip(
            optimize_dropdown,
            id="optimize-tooltip",
            label="Build molecule to optimize",
        ),
    ],
    gap="sm",
    className="menu-row",
)
