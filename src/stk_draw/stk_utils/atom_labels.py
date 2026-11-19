"""
Atom Labels
===========


Labels for atoms in the atom selects and view tooltips as atom id:
element, with any charge (e.g., "3: C" or "4: N+").
"""

import stk
from rdkit import Chem


def _charge_label(charge: int) -> str:
    if not charge:
        return ""
    sign = "+" if charge > 0 else "-"
    return sign if abs(charge) == 1 else f"{abs(charge)}{sign}"


def atom_label(atom_id: int, symbol: str, charge: int = 0) -> str:
    """An atom's label, e.g. "3: C" or "4: N+"."""
    return f"{atom_id}: {symbol}{_charge_label(charge)}"


def stk_atom_label(atom: stk.Atom) -> str:
    """The label of an stk atom."""
    return atom_label(atom.get_id(), atom.__class__.__name__, atom.get_charge())


def atom_option(atom_id: int, symbol: str, charge: int = 0) -> dict:
    """A dmc select option for an atom (dmc select values are strings)."""
    return {"value": str(atom_id), "label": atom_label(atom_id, symbol, charge)}


def stk_atom_options(mol: stk.Molecule) -> list[dict]:
    """Options for the atoms of an stk molecule."""
    return [
        {"value": str(atom.get_id()), "label": stk_atom_label(atom)}
        for atom in mol.get_atoms()
    ]


def smarts_atom_options(smarts_string: str) -> list[dict]:
    """Options for the atoms of a SMARTS string (none if it is invalid)."""
    mol = Chem.MolFromSmarts(smarts_string) if smarts_string else None
    if not mol:
        return []
    return [
        atom_option(atom.GetIdx(), atom.GetSymbol(), atom.GetFormalCharge())
        for atom in mol.GetAtoms()
    ]
