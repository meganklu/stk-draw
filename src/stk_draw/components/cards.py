from dash import html
import dash_mantine_components as dmc

from components.menu import bb_menu, graph_menu, mol_menu
from views.topology_graph import topology_graph_view
from views.stk_molecule import stk_molecule_view

bb_menu_card = dmc.Card(
    [
        html.Div(bb_menu, className="menu-card-header"),
        html.Div(
            dmc.Image(id="bb-image", src="", fit="contain"),
            className="card-body card-image-body",
        ),
    ],
    id="bb-menu-card",
    className="horizontal-card no-image",
    withBorder=True,
    padding=0,
)

topology_graph_card = dmc.Card(
    [
        html.Div(graph_menu, className="menu-card-header"),
        dmc.CardSection(
            children=[
                dmc.LoadingOverlay(
                    visible=True,
                    id="topology-graph-loading-overlay",
                    overlayProps={"blur": 2},
                    zIndex=10,
                ),
                dmc.FloatingTooltip(
                    label="",
                    id="topology-graph-tooltip",
                    disabled=True,
                    multiline=True,
                    offset=15,
                    boxWrapperProps={"w": "100%", "h": "100%"},
                    children=topology_graph_view,
                ),
            ],
            p="md",
            style={"flex": 1, "minHeight": 0},
        ),
    ],
    id="topology-graph-card",
    withBorder=True,
    padding=0,
)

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
