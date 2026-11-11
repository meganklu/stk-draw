import dash_vtk
from settings.interaction_modes import navigate_interaction
from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE

stk_molecule_view = dash_vtk.View(
    id="stk-molecule-view",
    pickingModes=["click", "hover"],
    interactorSettings=navigate_interaction,
    background=[1, 1, 1],
    triggerResetCamera=0,
    children=[
        dash_vtk.GeometryRepresentation(
            id="bonds-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="bonds-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="atoms-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="atoms-mesh",
                    state=EMPTY_COLORED_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="highlight-atom-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="highlight-atom-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="highlight-bond-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="highlight-bond-mesh",
                    state=EMPTY_MESH_STATE
                )
            ],
        ),
    ],
)
