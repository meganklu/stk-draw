"""
Hydrogens
=========


The atoms and bonds shown in the molecule views, where hydrogens can be hidden.
"""

import stk


def is_visible(atom: stk.Atom, show_hs: bool) -> bool:
    """Whether the atom is shown."""
    return show_hs or atom.get_atomic_number() != 1


def visible_atoms(mol: stk.Molecule, show_hs: bool) -> list[stk.Atom]:
    """The atoms shown in the molecule views."""
    return [atom for atom in mol.get_atoms() if is_visible(atom, show_hs)]


def visible_bonds(mol: stk.Molecule, show_hs: bool) -> list[stk.Bond]:
    """The bonds shown in the molecule views (both atoms must be shown)."""
    return [
        bond
        for bond in mol.get_bonds()
        if is_visible(bond.get_atom1(), show_hs)
        and is_visible(bond.get_atom2(), show_hs)
    ]
