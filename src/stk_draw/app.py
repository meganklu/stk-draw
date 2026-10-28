"""
App
=========


Plotly Dash app set up, layout, callback imports, and initialization.
"""

from dash import Dash, html
import dash_bootstrap_components as dbc
from dash_extensions import EventListener

from topology_graph.topology_graph import TopologyGraph
from views.topology_graph import topology_graph_view
from views.stk_molecule import stk_molecule_view
from components.stores import graph_stores, mol_stores, view_stores
from components.name_row import name_row
from components.menu import menu_row1, menu_row2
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
    initial_graph = TopologyGraph.from_dict(json.load(f))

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

building_blocks = [
    {"name": "bb1", "mol": bb1, "vertices": None},
    {"name": "bb2", "mol": bb2, "vertices": None}
]

# TODO: remove this initial_mol
initial_mol = stk.ConstructedMolecule(
    topology_graph=stk.cage.M3L6(
        building_blocks=(bb1, bb2),
        # optimizer=stk.MCHammer(),
    ),
)

# App Layout
app.layout = dbc.Container(
    fluid=True,
    style={"height": "100vh"},
    children=[
        graph_stores(initial_graph),
        mol_stores(initial_mol, building_blocks),
        view_stores(initial_tube_radius, initial_sphere_radius),
        EventListener(
            id="key-listener",
            events=[
                {"event": "keydown", "props": ["type", "key"]},
                {"event": "keyup", "props": ["type", "key"]},
            ],
        ),
        html.Div(
            [
                name_row(initial_graph),
                menu_row1,
                menu_row2(initial_graph),
            ],
            style={"height": "15%"},
        ),
        html.Div(
            children=[
                dbc.Row(
                    id="view-container",
                    style={"width": "100%", "height": "100%"},
                    children=[
                        dbc.Col(
                            topology_graph_view(
                                initial_graph,
                                initial_tube_radius,
                                initial_sphere_radius,
                            ),
                            width=6,
                        ),
                        dbc.Col(
                            stk_molecule_view(
                                initial_mol,
                                initial_tube_radius * 3,
                                initial_sphere_radius * 3,
                            ),
                            width=6,
                        ),
                    ],
                )
            ],
            style={"height": "85%"},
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
    ],
)

if __name__ == "__main__":
    app.run(debug=True)
