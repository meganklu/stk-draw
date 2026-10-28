"""
App
=========


Plotly Dash app set up, layout, callback imports, and initialization.
"""

from dash import Dash, html
import dash_bootstrap_components as dbc
from dash_extensions import EventListener

from views.topology_graph import topology_graph_view
from views.stk_molecule import stk_molecule_view
from stk_utils.stk_dict import mol_to_dict
from components.stores import graph_stores, mol_stores, view_stores, bb_stores
from components.name_row import name_row
from components.menu import view_menu, graph_menu, bb_menu, mol_menu
from settings.config import initial_tube_radius, initial_sphere_radius
import callbacks.topology_graph  # noqa: F401
import callbacks.stk_molecule  # noqa: F401
import callbacks.view  # noqa: F401
import callbacks.building_blocks  # noqa: F401
import stk
import json
import pathlib

# GUI setup
app = Dash(__name__, title="stk-draw", external_stylesheets=[dbc.themes.LITERA])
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
app.layout = html.Div([
    graph_stores(initial_graph_data),
    mol_stores(initial_bb_data),
    bb_stores(initial_bb_data),
    view_stores(initial_tube_radius, initial_sphere_radius),
    EventListener(
        id="key-listener",
        events=[
            {"event": "keydown", "props": ["type", "key"]},
            {"event": "keyup", "props": ["type", "key"]},
        ],
    ),
    html.Div(
        id="alerts",
        children=[],
        style={
            "position": "fixed",
            "bottom": "25px",
            "right": "25px",
            "zIndex": 1,
            "display": "flex",
            "flexDirection": "column",
            "gap": "8px",
        },
    ),
    dbc.Container(
        fluid=True,
        style={"height": "100vh"},
        children=[
            name_row,
            dbc.Row(
                [
                    dbc.Col(
                        [
                            view_menu,
                            dbc.Card(
                                dbc.CardBody(
                                    graph_menu
                                ),
                                outline=True,
                                color="primary",
                            ),
                        ],
                        width=6,
                    ),
                    dbc.Col(
                        [
                            dbc.Card(
                                dbc.CardBody(
                                    bb_menu
                                ),
                                outline=True,
                                color="primary",
                                class_name="mb-2"
                            ),
                            dbc.Card(
                                dbc.CardBody(
                                    mol_menu
                                ),
                                outline=True,
                                color="primary",
                            ),
                        ],
                        width=6,
                    ),
                ],
                class_name="mb-2",
                align="end",
            ),
            dbc.Row(
                id="view-container",
                style={"height": "75vh"},
                justify="center",
                children=[
                    dbc.Col(
                        dbc.Card(
                            [
                                # dbc.CardHeader(
                                #     graph_menu
                                # ),
                                dbc.CardBody(
                                    [topology_graph_view],
                                    style={"minHeight": 0},
                                ),
                            ],
                            id="topology-graph-card",
                            class_name="h-100",
                            outline=True,
                        ),
                        width=6,
                    ),
                    dbc.Col(
                        dbc.Card(
                            [
                                # dbc.CardHeader(
                                #     mol_menu
                                # ),
                                dbc.CardBody(
                                    [stk_molecule_view],
                                    style={"minHeight": 0},
                                ),
                            ],
                            id="stk-molecule-card",
                            class_name="h-100",
                            outline=True,
                        ),
                        width=6,
                    ),
                ],
            ),
        ],
    )
])

if __name__ == "__main__":
    app.run(debug=True)
