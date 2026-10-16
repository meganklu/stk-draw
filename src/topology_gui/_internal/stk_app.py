"""
App for stk viewer
=========


Plotly Dash app with callbacks.
"""

from dash import (
    Dash,
    Input,
    Output,
    State,
    html,
    dcc,
    no_update,
    ClientsideFunction,
)
import dash_vtk
import dash_bootstrap_components as dbc

from topology_gui._internal.utils.graph_selection import (
    closest_vertex,
    closest_edge,
)

from topology_gui._internal.mesh_states.stk_molecule import (
    mol_tubes_mesh_state,
    mol_spheres_mesh_state,
)
from topology_gui._internal.mesh_states.selection import (
    highlight_vertices_mesh_state,
    highlight_edge_mesh_state,
)
from topology_gui._internal.menu.interaction_modes import (
    navigate_interaction,
    manipulate_interaction,
)

import numpy as np

import stk

bb1 = stk.BuildingBlock("NCCN", [stk.PrimaryAminoFactory()])
bb2 = stk.BuildingBlock(
    smiles="O=CC(C=O)CC=O",
    functional_groups=[stk.AldehydeFactory()],
)
cage = stk.ConstructedMolecule(
    topology_graph=stk.cage.FourPlusSix(
        building_blocks=(bb1, bb2),
        optimizer=stk.MCHammer(),
    ),
)

import stk

host = stk.ConstructedMolecule(
    topology_graph=stk.cage.FourPlusSix(
        building_blocks=(
            stk.BuildingBlock(
                smiles='NC1CCCCC1N',
                functional_groups=[
                    stk.PrimaryAminoFactory(),
                ],
            ),
            stk.BuildingBlock(
                smiles='O=Cc1cc(C=O)cc(C=O)c1',
                functional_groups=[stk.AldehydeFactory()],
            ),
        ),
        optimizer=stk.MCHammer(),
    ),
)
complex = stk.ConstructedMolecule(
    topology_graph=stk.host_guest.Complex(
        host=stk.BuildingBlock.init_from_molecule(host),
        guests=stk.host_guest.Guest(
            building_block=stk.BuildingBlock('[Br][Br]'),
        ),
    ),
)

app = Dash(
    __name__, title="topology-gui", external_stylesheets=[dbc.themes.YETI]
)
server = app.server

initial_tube_radius = 0.15
initial_sphere_radius = 0.3

view = dash_vtk.View(
    id="view",
    pickingModes=["click"],
    interactorSettings=navigate_interaction,
    background=[1, 1, 1],
    triggerResetCamera=0,
    children=[
        dash_vtk.GeometryRepresentation(
            id="tubes-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="tubes-mesh",
                    state=mol_tubes_mesh_state(complex, initial_tube_radius),
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="spheres-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="spheres-mesh",
                    state=mol_spheres_mesh_state(
                        complex, initial_sphere_radius
                    ),
                )
            ],
        ),
        # dash_vtk.GeometryRepresentation(
        #     id="highlight-vertex-rep",
        #     actor={"visibility": False},
        #     property={"color": [1, 1, 1], "opacity": 0.25},
        #     children=[
        #         dash_vtk.Mesh(
        #             id="highlight-vertex-mesh",
        #             state=highlight_vertices_mesh_state(
        #                 initial_graph.get_vertex_info()[1][0],
        #                 initial_sphere_radius,
        #             ),
        #         )
        #     ],
        # ),
        # dash_vtk.GeometryRepresentation(
        #     id="highlight-edge-rep",
        #     actor={"visibility": False},
        #     property={"color": [1, 1, 1], "opacity": 0.25},
        #     children=[
        #         dash_vtk.Mesh(
        #             id="highlight-edge-mesh",
        #             state=highlight_edge_mesh_state(
        #                 initial_graph.get_vertex_info()[1][0],
        #                 initial_graph.get_vertex_info()[1][1],
        #                 initial_tube_radius,
        #             ),
        #         )
        #     ],
        # ),
    ],
)

app.layout = dbc.Container(
    fluid=True,
    style={"height": "100vh"},
    children=[
        # dcc.Store(id="graph", data=initial_graph.to_dict()),
        # dcc.Store(id="selected-vertices", data=None),
        # dcc.Store(id="selected-edge", data=None),
        # dcc.Store(
        #     id="drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
        # ),
        # dcc.Store(id="tube-radius", data=initial_tube_radius),
        # dcc.Store(id="sphere-radius", data=initial_sphere_radius),
        # EventListener(
        #     id="shift-listener",
        #     events=[
        #         {"event": "keydown", "props": ["type", "key", "shiftKey"]},
        #         {"event": "keyup", "props": ["type", "key", "shiftKey"]},
        #     ],
        # ),
        # html.Div(
        #     [
        #         name_row,
        #         menu_row,
        #     ],
        #     style={"height": "12%"},
        # ),
        html.Div(
            children=[
                html.Div(
                    id="view-container",
                    style={"width": "100%", "height": "100%"},
                    children=[view],
                )
            ],
            style={"height": "88%"},
        ),
        # dbc.Alert(
        #     id="tooltip",
        #     color="info",
        #     is_open=False,
        #     fade=False,
        #     style={
        #         "position": "fixed",
        #         "bottom": "25px",
        #         "left": "25px",
        #         "zIndex": 1,
        #         "whiteSpace": "pre-line",
        #     },
        # ),
    ],
)

if __name__ == "__main__":
    app.run(debug=True)