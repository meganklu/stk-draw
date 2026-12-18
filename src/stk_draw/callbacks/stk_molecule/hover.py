"""
stk Molecule Hover Callbacks
============================


Callbacks for the stk molecule view tooltip.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
)
from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
from stk_utils.atom_labels import stk_atom_label
from stk_utils.hydrogens import visible_atoms, visible_bonds
from stk_utils.stk_dict import mol_from_dict
import numpy as np


@callback(
    Output("mol-view-tooltip", "label"),
    Output("mol-view-tooltip", "disabled"),
    Input("mol-view", "hoverInfo"),
    State("mol", "data"),
    State("mol-show-hs", "data"),
    prevent_initial_call=True,
)
def hover_mol(info, mol_data, show_hs):
    if not info or "representationId" not in info:
        return "", True

    point = np.array(info["worldPosition"])
    mol = mol_from_dict(mol_data)
    atoms = {atom.get_id(): atom for atom in visible_atoms(mol, show_hs)}
    atom_ids = np.array(list(atoms.keys()))
    atom_positions = mol.get_position_matrix()[atom_ids]

    if info["representationId"] in ("mol-atoms-rep", "mol-highlight-atoms-rep"):
        # Select index of the atom closest to the mouse click position
        atom_id = int(closest_vertex(point, atom_ids, atom_positions))
        atom = atoms[atom_id]
        x, y, z = mol.get_position_matrix()[atom_id]
        return (
            f"Atom {stk_atom_label(atom)} at ({x:.2f}, {y:.2f}, {z:.2f})",
            False
        )

    if info["representationId"] in ("mol-bonds-rep", "mol-highlight-bonds-rep"):
        bonds = {}
        for bond in visible_bonds(mol, show_hs):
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
        label1 = stk_atom_label(atoms[atom1_id])
        label2 = stk_atom_label(atoms[atom2_id])
        order = bond.get_order() if bond is not None else "?"
        return (
            f"Bond between atom {label1} and atom {label2} with order {order}",
            False
        )

    return "", True
