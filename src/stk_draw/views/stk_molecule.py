import dash_vtk
from settings.interaction_modes import navigate_interaction
from mesh_states.selection import (
    highlight_spheres_mesh_state,
    highlight_tube_mesh_state,
)
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)


def stk_molecule_view(initial_mol, initial_tube_radius, initial_sphere_radius):
    return dash_vtk.View(
        id="stk-molecule-view",
        pickingModes=["click"],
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
                        state=bonds_mesh_state(
                            initial_mol,
                            initial_sphere_radius,
                            initial_tube_radius,
                        ),
                    )
                ],
            ),
            dash_vtk.GeometryRepresentation(
                id="atoms-rep",
                mapper={"colorMode": 2},
                children=[
                    dash_vtk.Mesh(
                        id="atoms-mesh",
                        state=atoms_mesh_state(
                            initial_mol, initial_sphere_radius
                        ),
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
                        state=highlight_spheres_mesh_state(
                            initial_mol.get_position_matrix()[0],
                            initial_sphere_radius,
                        ),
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
                        state=highlight_tube_mesh_state(
                            initial_mol.get_position_matrix()[0],
                            initial_mol.get_position_matrix()[1],
                            initial_tube_radius,
                        ),
                    )
                ],
            ),
        ],
    )
