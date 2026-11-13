"""
stk Molecule Rendering Callbacks
================================


Callbacks for rendering the stk molecule view.
"""

from dash import (
    callback,
    Input,
    Output,
    ctx,
    no_update,
)
from stk_utils.stk_dict import mol_from_dict
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.selection import (
    highlight_spheres_mesh_state,
    highlight_tubes_mesh_state,
)
from mesh_states.empty import EMPTY_COLORED_MESH_STATE
import time


@callback(
    Output("bonds-mesh", "state"),
    Output("atoms-mesh", "state"),
    Output("stk-molecule-view", "triggerResetCamera"),
    Output("stk-molecule-loading-overlay", "visible"),
    Input("mol", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
    Input("stk-molecule-view-settled", "data"),
)
def render_mol(mol_data, tube_radius, sphere_radius, color_mode, vtk_settled):
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-toggle" else time.time()
    if mol_data:
        mol = mol_from_dict(mol_data)
        return (
            bonds_mesh_state(mol, sphere_radius * 3, tube_radius * 3, color_mode),
            atoms_mesh_state(mol, sphere_radius * 3, color_mode),
            reset,
            False,
        )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset, False


@callback(
    Output("highlight-atom-mesh", "state"),
    Output("highlight-atom-rep", "actor"),
    Input("selected-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("mol", "data"),
)
def render_selected_atoms(selected_atoms, sphere_radius, mol_data):
    if selected_atoms is None or mol_data is None:
        return no_update, {"visibility": False}
    mol = mol_from_dict(mol_data)
    all_positions = mol.get_position_matrix()
    positions = []
    for id in selected_atoms:
        positions.append(all_positions[id])
    return highlight_spheres_mesh_state(positions, sphere_radius * 3), {
        "visibility": True
    }


@callback(
    Output("highlight-bond-mesh", "state"),
    Output("highlight-bond-rep", "actor"),
    Input("selected-bonds", "data"),
    Input("tube-radius", "data"),
    Input("mol", "data"),
)
def render_selected_bonds(selected_bonds, tube_radius, mol_data):
    if selected_bonds is None or mol_data is None:
        return no_update, {"visibility": False}
    mol = mol_from_dict(mol_data)
    positions = mol.get_position_matrix()
    return (
        highlight_tubes_mesh_state(
            [(positions[atom1], positions[atom2]) for atom1, atom2 in selected_bonds],
            tube_radius * 3,
        ),
        {"visibility": True},
    )


@callback(
     Output("stk-molecule-card", "data-status"),
     Input("bonds-mesh", "state"),
     Input("atoms-mesh", "state"),
)
def set_mol_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_COLORED_MESH_STATE and atoms_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"
