import dash_vtk
from settings.interaction_modes import navigate_interaction
from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE


bb_view = dash_vtk.View(
    id="bb-view",
    pickingModes=["hover"],
    interactorSettings=navigate_interaction,
    background=[1, 1, 1],
    triggerResetCamera=0,
    children=[
        dash_vtk.GeometryRepresentation(
            id="bb-bonds-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="bb-bonds-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="bb-atoms-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="bb-atoms-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        # Highlights functional group atoms (only on the edit functional groups tab)
        dash_vtk.GeometryRepresentation(
            id="bb-highlight-atoms-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="bb-highlight-atoms-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
    ],
)
