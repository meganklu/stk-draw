from dash import html
import dash_mantine_components as dmc

from components.stk_molecule.menu import mol_menu
from components.stk_molecule.view import stk_molecule_view


stk_molecule_card = dmc.Card(
    [
        html.Div(mol_menu, className="menu-card-header"),
        dmc.CardSection(
            children=[
                dmc.LoadingOverlay(
                    visible=True,
                    id="stk-molecule-loading-overlay",
                    overlayProps={"blur": 2},
                    zIndex=10,
                ),
                dmc.FloatingTooltip(
                    label="",
                    id="stk-molecule-tooltip",
                    disabled=True,
                    multiline=True,
                    offset=15,
                    boxWrapperProps={"w": "100%", "h": "100%"},
                    children=stk_molecule_view,
                ),
            ],
            p="md",
            style={"flex": 1, "minHeight": 0},
        ),
    ],
    id="stk-molecule-card",
    withBorder=True,
    padding=0,
)
