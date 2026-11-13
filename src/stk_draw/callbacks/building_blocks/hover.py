"""
Building Block Hover Callbacks
==============================


Callbacks for the building block view tooltip.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
)
import numpy as np
from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
from stk_utils.stk_dict import (
    mol_from_dict,
)


@callback(
    Output("building-block-tooltip", "label"),
    Output("building-block-tooltip", "disabled"),
    Input("building-block-view", "hoverInfo"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def hover_bb(info, selected_bb, bb_data):
    if not info or "representationId" not in info:
        return "", True

    if selected_bb:
        bb_mol_data = bb_data[int(selected_bb)]["mol"]
        if bb_mol_data:
            mol = mol_from_dict(bb_mol_data)

            point = np.array(info["worldPosition"])
            atoms = {atom.get_id(): atom for atom in mol.get_atoms()}
            atom_ids = np.array(list(atoms.keys()))
            atom_positions = mol.get_position_matrix()

            if info["representationId"] in ("bb-atoms-rep", "bb-highlight-atom-rep"):
                # Select index of the atom closest to the mouse click position
                atom_id = int(closest_vertex(point, atom_ids, atom_positions))
                atom = atoms[atom_id]
                x, y, z = atom_positions[atom_id]
                return (
                    f"Atom {atom_id}: {atom.__class__.__name__} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    False
                )

            if info["representationId"] in ("bb-bonds-rep"):
                bonds = {}
                for bond in mol.get_bonds():
                    atom1 = bond.get_atom1().get_id()
                    atom2 = bond.get_atom2().get_id()
                    bonds[(atom1, atom2)] = bond
                bond_atom_ids = np.array(list(bonds.keys()))

                (atom1_id, atom2_id) = closest_edge(
                    point, atom_ids, atom_positions, bond_atom_ids
                )
                atom1_id, atom2_id = sorted((int(atom1_id), int(atom2_id)))
                bond = bonds.get((atom1_id, atom2_id)) or bonds.get(
                    (atom2_id, atom1_id)
                )
                element1 = atoms[atom1_id].__class__.__name__
                element2 = atoms[atom2_id].__class__.__name__
                order = bond.get_order() if bond is not None else "?"
                return (
                    f"Bond between atom {atom1_id} ({element1}) and atom {atom2_id} ({element2}) with order {order}",
                    False
                )

    return "", True
