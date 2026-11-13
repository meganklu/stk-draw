import dash_vtk
from settings.interaction_modes import navigate_interaction
from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE

mol_view = dash_vtk.View(
    id="mol-view",
    pickingModes=["hover"],
    interactorSettings=navigate_interaction,
    background=[1, 1, 1],
    triggerResetCamera=0,
    children=[
        dash_vtk.GeometryRepresentation(
            id="mol-bonds-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="mol-bonds-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="mol-atoms-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="mol-atoms-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="mol-highlight-atoms-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="mol-highlight-atoms-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="mol-highlight-bonds-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="mol-highlight-bonds-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
    ],
)
