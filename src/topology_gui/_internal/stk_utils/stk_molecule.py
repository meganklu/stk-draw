from collections import abc

import numpy as np

import stk

# https://www.umass.edu/microbio/chime/pe_beta/pe/shared/cpk-rgb.htm
CPK_COLOR_SCHEME = {
    6: [200,200,200], # C
    8: [240,0,0], # O
    1: [255,255,255], # H
    7: [143,143,255], # N
    16: [255,200,50], # S
    17: [0,255,0], # Cl
    5: [0,255,0], # B
    15: [255,165,0], # P
    26: [255,165,0], # Fe
    56: [255,165,0], # Ba
    11: [0,0,255], # Na
    12: [34,139,34], # Mg
    30: [165,42,42], # Zn
    29: [165,42,42], # Cu
    28: [165,42,42], # Ni
    35: [165,42,42], # B
    20: [128,128,144], # Ca
    25: [128,128,144], # Mn
    13: [128,128,144], # Al
    22: [128,128,144], # Ti
    24: [128,128,144], # Cr
    47: [128,128,144], # Ag
    9: [218,165,32], # F
    14: [218,165,32], # Si
    79: [218,165,32], # Au
    53: [160,32.240], # I
    3: [178,34,34], # Li
    2: [255,192,203] # He
}
UNKNOWN_COLOR = [255,20,147]

def get_pyvista_info(mol: stk.Molecule) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Get points, lines, and colors for a PyVista PolyData object.

    Returns:
        A tuple of arrays for the atom positions (points), atom indices of the bonds (2 before each vertex pair; lines), and colors.
    """
    clone = mol.with_canonical_atom_ordering()
    atom_positions = clone.get_position_matrix()

    atom_colors = []
    for atom in clone.get_atoms():
        atomic_number = atom.get_atomic_number()
        if atomic_number in CPK_COLOR_SCHEME:
            atom_colors.append(CPK_COLOR_SCHEME[atomic_number])
        else:
            atom_colors.append(UNKNOWN_COLOR)

    bonds = []
    bond_orders = []
    for bond in clone.get_bonds():
        bonds.append([2, bond.get_atom1().get_id(), bond.get_atom2().get_id()])
        bond_orders.append(bond.get_order())
    
    return (
        np.array(atom_positions, dtype=np.float64),
        np.array(bonds, dtype=int),
        np.array(atom_colors, dtype=np.uint8),
    )
