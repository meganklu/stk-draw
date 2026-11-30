import dash_vtk

from settings.interaction_modes import (
    navigate_interaction,
)
from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE


graph_view = dash_vtk.View(
    id="graph-view",
    pickingModes=["click", "hover"],
    interactorSettings=navigate_interaction,
    background=[1, 1, 1],
    triggerResetCamera=0,
    children=[
        dash_vtk.GeometryRepresentation(
            id="graph-edges-rep",
            children=[
                dash_vtk.Mesh(
                    id="graph-edges-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="graph-vertices-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="graph-vertices-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="graph-highlight-vertices-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="graph-highlight-vertices-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="graph-highlight-edges-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="graph-highlight-edges-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
    ],
)
