"""
App
=========


Plotly Dash app set up, layout, callback imports, and initialization.
"""

import callbacks.building_blocks  # noqa: F401
import callbacks.functional_groups  # noqa: F401
import callbacks.stk_molecule  # noqa: F401
import callbacks.topology_graph  # noqa: F401
import callbacks.view  # noqa: F401
import dash
from dash import Dash, html
import dash_mantine_components as dmc
import stk
from components.cards import (
    bb_menu_card,
    stk_molecule_card,
    topology_graph_card,
)
from components.menu import view_menu, nav_drawer
from components.name_row import name_row
from components.stores import bb_stores, graph_stores, mol_stores, view_stores
from dash import Dash, html
from settings.config import initial_sphere_radius, initial_tube_radius
from settings.theme import THEME
from stk_utils.stk_dict import mol_to_dict
from topology_graph.topology_graph import TopologyGraph

scripts = [
    "https://unpkg.com/hotkeys-js@4.1.2/dist/hotkeys-js.min.js",
]

# GUI setup
dash._dash_renderer._set_react_version("19.2.4")
app = Dash(
    __name__,
    title="stk-draw",
    external_scripts=scripts,
)
dmc.pre_render_color_scheme()
server = app.server

# TopologyGraph initialization with 3p6 triangle
initial_graph = TopologyGraph.from_stk_code(
    "TwoPlusFour", "cage", stk.cage.TwoPlusFour
)
initial_graph_data = initial_graph.to_dict()

# Building block initialization
bb1 = stk.BuildingBlock(
    smiles="[Pd+2]",
    functional_groups=(stk.SingleAtom(stk.Pd(0, charge=2)) for i in range(4)),
    position_matrix=[[0, 0, 0]],
)

bb2 = stk.BuildingBlock(
    smiles="N1=CC=CC(C#CC2=CC=CC(C#CC3=CC=CN=C3)=C2)=C1",
    functional_groups=[
        stk.SmartsFunctionalGroupFactory(
            smarts="[#6]~[#7X2]~[#6]",
            bonders=(1,),
            deleters=(),
        ),
    ],
)

bb3 = stk.BuildingBlock(
    smiles="N1=CC=CC(C#CC2=CN=CC=C2)=C1",
    functional_groups=[
        stk.SmartsFunctionalGroupFactory(
            smarts="[#6]~[#7X2]~[#6]",
            bonders=(1,),
            deleters=(),
        ),
    ],
)

initial_bb_data = [
    {"name": "bb1", "mol": mol_to_dict(bb1), "vertices": (0, 1)},
    {"name": "bb2", "mol": mol_to_dict(bb2), "vertices": (2, 4)},
    {"name": "bb3", "mol": mol_to_dict(bb3), "vertices": (3, 5)},
]


# App Layout
app.layout = dmc.MantineProvider(
    theme=THEME,
    defaultColorScheme="auto",
    children=html.Div([
        graph_stores(initial_graph_data),
        mol_stores(),
        bb_stores(initial_bb_data),
        view_stores(initial_tube_radius, initial_sphere_radius),
        dmc.NotificationContainer(
            id="notifications",
            position="top-right",
            withAutoCloseProgress=True,
            limit=3,
        ),
        dmc.Container(
            fluid=True,
            pt="xs",
            className="app-container",
            children=[
                nav_drawer,
                name_row,
                view_menu,
                # Sized in styles.css: fills the remaining window height on
                # desktop, replaced by stacked cards on smaller screens
                dmc.Splitter(
                    id="cards-container",
                    orientation="vertical",
                    children=[
                        dmc.SplitterPane(
                            bb_menu_card,
                            # Fixed size that fits the menu at any window height
                            defaultSize="8rem",
                            # Height of the card's menu, below which the pane would scroll
                            collapseThreshold="6.75rem",
                            collapsible=True,
                        ),
                        dmc.SplitterPane(
                            dmc.Splitter(
                                id="view-container",
                                children=[
                                    dmc.SplitterPane(
                                        topology_graph_card,
                                        defaultSize=50,
                                        collapseThreshold=20,
                                        collapsible=True,
                                    ),
                                    dmc.SplitterPane(
                                        stk_molecule_card,
                                        defaultSize=50,
                                        collapseThreshold=20,
                                        collapsible=True,
                                    ),
                                ],
                            ),
                            id="view-pane",
                            defaultSize=100, # height of the pane determined by css (fill window)
                            min=60,
                            collapsible=False,
                        ),
                    ],
                )
            ],
        ),
    ]),
)

if __name__ == "__main__":
    app.run(debug=True)
