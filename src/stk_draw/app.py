"""
App
=========


Plotly Dash app set up, layout, callback imports, and initialization.
"""

import dash
from dash import Dash, html
import dash_mantine_components as dmc
from dash_extensions import EventListener

from stk_utils.stk_dict import mol_to_dict
from components.stores import graph_stores, mol_stores, view_stores, bb_stores
from components.name_row import name_row
from components.menu import view_menu
from components.cards import bb_menu_card, topology_graph_card, stk_molecule_card
from settings.config import initial_tube_radius, initial_sphere_radius
import callbacks.topology_graph  # noqa: F401
import callbacks.stk_molecule  # noqa: F401
import callbacks.view  # noqa: F401
import callbacks.building_blocks  # noqa: F401
import callbacks.functional_groups  # noqa: F401
import stk
import json
import pathlib

# GUI setup
dash._dash_renderer._set_react_version("19.2.4")
app = Dash(__name__, title="stk-draw")
dmc.pre_render_color_scheme()
server = app.server

# TopologyGraph initialization with 3p6 triangle
json_file = pathlib.Path(__file__).parent / "3p6_triangle.json"
with json_file.open("r") as f:
    initial_graph_data = json.load(f)

# Building block initialization
bb1 = stk.BuildingBlock(
    smiles="[Pd+2]",
    functional_groups=(stk.SingleAtom(stk.Pd(0, charge=2)) for i in range(4)),
    position_matrix=[[0, 0, 0]],
)

bb2 = stk.BuildingBlock(
    smiles="C1=NC=CC(C2=CC=CC(C3=CC=NC=C3)=C2)=C1",
    functional_groups=[
        stk.SmartsFunctionalGroupFactory(
            smarts="[#6]~[#7X2]~[#6]",
            bonders=(1,),
            deleters=(),
        ),
    ],
)

initial_bb_data = [
    {"name": "bb1", "mol": mol_to_dict(bb1), "vertices": None},
    {"name": "bb2", "mol": mol_to_dict(bb2), "vertices": None}
]


# App Layout
app.layout = dmc.MantineProvider(
    defaultColorScheme="auto",
    children=html.Div([
        graph_stores(initial_graph_data),
        mol_stores(initial_bb_data),
        bb_stores(initial_bb_data),
        view_stores(initial_tube_radius, initial_sphere_radius),
        EventListener(
            id="key-listener",
            events=[
                {"event": "keydown", "props": ["type", "key", "target.type"]},
                {"event": "keyup", "props": ["type", "key", "target.type"]},
            ],
        ),
        dmc.NotificationContainer(
            id="notifications",
            position="top-right",
            withAutoCloseProgress=True,
        ),
        dmc.Container(
            fluid=True,
            pt="xs",
            className="app-container",
            children=[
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
