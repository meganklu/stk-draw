import dash_vtk
from settings.interaction_modes import navigate_interaction
from mesh_states.empty import EMPTY_COLORED_MESH_STATE


building_block_view = dash_vtk.View(
    id="building-block-view",
    pickingModes=["click"],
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
    ],
)
