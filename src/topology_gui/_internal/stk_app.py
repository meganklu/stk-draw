"""
App for stk viewer
=========


Plotly Dash app with callbacks.
"""

import json
import pathlib
from collections import abc

import dash_bootstrap_components as dbc
import dash_vtk
import numpy as np
import stk
import stko
from dash import (
    ClientsideFunction,
    Dash,
    Input,
    Output,
    State,
    dcc,
    html,
    no_update,
)

from topology_gui._internal.menu.interaction_modes import (
    manipulate_interaction,
    navigate_interaction,
)
from topology_gui._internal.mesh_states.selection import (
    highlight_edge_mesh_state,
    highlight_vertices_mesh_state,
)
from topology_gui._internal.mesh_states.stk_molecule import (
    mol_spheres_mesh_state,
    mol_tubes_mesh_state,
)
from topology_gui._internal.utils.graph_selection import (
    closest_edge,
    closest_vertex,
)


class CustomTopology:
    """Container for a custom topology graph."""

    def __init__(  # noqa: PLR0913
        self,
        topology_type: str,
        building_blocks: (
            abc.Iterable[stk.BuildingBlock]
            | dict[stk.BuildingBlock, abc.Sequence[int]]
        ),
        vertex_prototypes: abc.Sequence[stk.Vertex],
        edge_prototypes: abc.Sequence[stk.Edge],
        vertex_alignments: dict[int, int] | None = None,
        vertex_positions: dict[int, np.ndarray] | None = None,
        reaction_factory: stk.ReactionFactory = stk.GenericReactionFactory(),  # noqa: B008
        num_processes: int = 1,
        optimizer: stk.Optimizer = stk.NullOptimizer(),  # noqa: B008
        scale_multiplier: float = 1.0,
    ) -> None:
        """Initialize."""

        type_dict = {"cage": stk.cage.Cage, "complex": stk.complex.Complex}

        class InternalTopology(type_dict[topology_type]):
            _vertex_prototypes = vertex_prototypes  # type: ignore[assignment]
            _edge_prototypes = edge_prototypes  # type: ignore[assignment]

        self._topology_graph = InternalTopology(
            building_blocks=building_blocks,
            vertex_alignments=vertex_alignments,
            vertex_positions=vertex_positions,
            reaction_factory=reaction_factory,
            num_processes=num_processes,
            scale_multiplier=scale_multiplier,
            optimizer=optimizer,
        )

    def construct(self) -> stk.ConstructionResult:
        """Construct topology."""
        return self._topology_graph.construct()


json_file = pathlib.Path("3p6_triangle.json")

with json_file.open("r") as f:
    tgraph = json.load(f)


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

cage = stk.ConstructedMolecule(
    topology_graph=stk.cage.M3L6(
        building_blocks=(bb1, bb2),
        # optimizer=stk.MCHammer(),
    ),
)

vertex_mapping = {
    "MetalVertex": stk.cage.NonLinearVertex,
    "BiDentateLigandVertex": stk.cage.LinearVertex,
}
vertex_prototypes = [
    vertex_mapping[k["type"]](
        id=k["id"],
        position=k["position"],
        use_neighbor_placement=False,
        aligner_edge=0,
    )
    for k in tgraph["vertices"]
]
id_mapping: dict[int, stk.Vertex] = {i.get_id(): i for i in vertex_prototypes}

edge_prototypes = []
for edge in tgraph["edges"]:
    for _ in range(edge["num_connections"]):
        edge_prototypes.append(
            stk.Edge(
                id=len(edge_prototypes),
                vertex1=id_mapping[edge["vertex1_id"]],
                vertex2=id_mapping[edge["vertex2_id"]],
                periodicity=(0, 0, 0),
                position=None,
            )
        )

print(vertex_prototypes)
print(edge_prototypes)

cage = stk.ConstructedMolecule(
    topology_graph=CustomTopology(
        building_blocks=(bb1, bb2),
        vertex_prototypes=vertex_prototypes,
        edge_prototypes=edge_prototypes,
        # vertex_alignments=vertex_alignments,
        # vertex_positions=vertex_positions,
        reaction_factory=stk.DativeReactionFactory(
            stk.GenericReactionFactory(
                bond_orders={
                    frozenset(
                        {
                            stk.GenericFunctionalGroup,
                            stk.SingleAtom,
                        }
                    ): 9,
                },
            ),
        ),
        # num_processes: int = 1,
        # optimizer: stk.Optimizer = stk.NullOptimizer(),  # noqa: B008
        # scale_multiplier: float = 1.0,
        # optimizer=stk.MCHammer(),
    ),
)

# gfnff = stko.OptimizerSequence(
#     stko.GFNFFTopo(
#         version="harmonic2020",
#         charge=6,
#         solvent="dmso",
#         square_planar=True,
#     ),
#     stko.GFNFFTopo(
#         version="conformer2020",
#         charge=6,
#         solvent="dmso",
#         square_planar=True,
#     ),
# )
# cage = gfnff.optimize(cage)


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
                    state=mol_tubes_mesh_state(cage, initial_tube_radius),
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="spheres-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="spheres-mesh",
                    state=mol_spheres_mesh_state(cage, initial_sphere_radius),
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
