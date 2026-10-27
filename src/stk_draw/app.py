"""
App
=========


Plotly Dash app set up, layout, and callback imports.
"""

from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
from dash_extensions import EventListener

from topology_graph.topology_graph import TopologyGraph
from views.topology_graph import topology_graph_view
from views.stk_molecule import stk_molecule_view
from stk_utils.stk_dict import mol_to_dict
from components.name_row import name_row
from components.menu_row import menu_row
from settings.config import initial_tube_radius, initial_sphere_radius
import callbacks.topology_graph  # noqa: F401
import callbacks.stk_molecule  # noqa: F401
import callbacks.view  # noqa: F401
import stk
import json
import pathlib

# from demo_zr_cluster import initial_graph_dict

# GUI setup
app = Dash(__name__, title="stk-draw", external_stylesheets=[dbc.themes.YETI])
server = app.server

# TopologyGraph initialization with Zr cluster
# initial_graph = TopologyGraph.from_dict(initial_graph_dict())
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

# TODO: remove this initial_cage
initial_cage = stk.ConstructedMolecule(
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
        dcc.Store(id="graph", data=initial_graph.to_dict()),
        dcc.Store(id="selected-vertices", data=None),
        dcc.Store(id="selected-edge", data=None),
        dcc.Store(id="drag-origin", data=None),
        dcc.Store(
            id="drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
        ),
        dcc.Store(id="tube-radius", data=initial_tube_radius),
        dcc.Store(id="sphere-radius", data=initial_sphere_radius),
        dcc.Store(id="mol", data=mol_to_dict(initial_cage)),
        dcc.Store(
            id="building-blocks", data=[mol_to_dict(bb1), mol_to_dict(bb2)]
        ),
        dcc.Store(id="selected-atoms", data=None),
        dcc.Store(id="selected-bond", data=None),
        dcc.Store(id="optimizer", data=None),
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
                menu_row(initial_graph),
            ],
            style={"height": "12%"},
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
                                initial_cage,
                                initial_tube_radius * 3,
                                initial_sphere_radius * 3,
                            ),
                            width=6,
                        ),
                    ],
                )
            ],
            style={"height": "88%"},
        ),
        html.Div(
            id="alerts",
            children=[],
            style={
                "position": "fixed",
                "bottom": "25px",
                "left": "25px",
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
