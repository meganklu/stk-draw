import dash_vtk

from settings.interaction_modes import (
    navigate_interaction,
)
from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE


topology_graph_view = dash_vtk.View(
    id="topology-graph-view",
    pickingModes=["click", "hover"],
    interactorSettings=navigate_interaction,
    background=[1, 1, 1],
    triggerResetCamera=0,
    children=[
        dash_vtk.GeometryRepresentation(
            id="edges-rep",
            children=[
                dash_vtk.Mesh(
                    id="edges-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="vertices-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="vertices-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="highlight-vertex-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="highlight-vertex-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="highlight-edge-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="highlight-edge-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
    ],
)
