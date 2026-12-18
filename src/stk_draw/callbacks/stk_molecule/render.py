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
from stk_utils.pyvista_info import bond_n_lines
from utils.geometry import parallel_line_half_width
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
    Output("mol-bonds-mesh", "state"),
    Output("mol-atoms-mesh", "state"),
    Output("mol-view", "triggerResetCamera"),
    Output("mol-loading-overlay", "visible"),
    Input("mol", "data"),
    Input("mol-tube-radius", "data"),
    Input("mol-sphere-radius", "data"),
    Input("mol-show-hs", "data"),
    Input("color-mode-toggle", "computedColorScheme"),
    Input("mol-view-settled", "data"),
)
def render_mol(mol_data, tube_radius, sphere_radius, show_hs, color_mode, vtk_settled):
    # Keep the camera when only the atom colors or shown hydrogens change
    keep_camera = ctx.triggered_id in ("color-mode-toggle", "mol-show-hs")
    reset = no_update if keep_camera else time.time()
    if mol_data:
        mol = mol_from_dict(mol_data)
        return (
            bonds_mesh_state(mol, sphere_radius, tube_radius, color_mode, show_hs),
            atoms_mesh_state(mol, sphere_radius, color_mode, show_hs),
            reset,
            False,
        )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset, False


@callback(
    Output("mol-highlight-atoms-mesh", "state"),
    Output("mol-highlight-atoms-rep", "actor"),
    Input("mol-selected-atoms", "data"),
    Input("mol-sphere-radius", "data"),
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
    return highlight_spheres_mesh_state(positions, sphere_radius), {
        "visibility": True
    }


@callback(
    Output("mol-highlight-bonds-mesh", "state"),
    Output("mol-highlight-bonds-rep", "actor"),
    Input("mol-selected-bonds", "data"),
    Input("mol-tube-radius", "data"),
    Input("mol-sphere-radius", "data"),
    Input("mol", "data"),
)
def render_selected_bonds(selected_bonds, tube_radius, sphere_radius, mol_data):
    if selected_bonds is None or mol_data is None:
        return no_update, {"visibility": False}
    mol = mol_from_dict(mol_data)
    positions = mol.get_position_matrix()
    bond_orders = {
        tuple(sorted((bond.get_atom1().get_id(), bond.get_atom2().get_id()))): bond.get_order()
        for bond in mol.get_bonds()
    }
    return (
        highlight_tubes_mesh_state(
            [(positions[atom1], positions[atom2]) for atom1, atom2 in selected_bonds],
            tube_radius,
            [
                parallel_line_half_width(
                    bond_n_lines(
                        bond_orders.get(tuple(sorted((atom1, atom2))), 1)
                    ),
                    sphere_radius,
                    tube_radius,
                )
                for atom1, atom2 in selected_bonds
            ],
        ),
        {"visibility": True},
    )


@callback(
     Output("mol-card", "data-status"),
     Input("mol-bonds-mesh", "state"),
     Input("mol-atoms-mesh", "state"),
)
def set_mol_card_color(bonds_mesh_state, atoms_mesh_state):
    if bonds_mesh_state == EMPTY_COLORED_MESH_STATE and atoms_mesh_state == EMPTY_COLORED_MESH_STATE:
        return "danger"
    return "primary"
