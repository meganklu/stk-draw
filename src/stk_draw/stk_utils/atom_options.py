"""
Atom Options
============


Options for the atom selects as atom id:
element, with any charge (e.g., "3: C" or "4: N+").
"""

import stk
from rdkit import Chem


def _charge_label(charge: int) -> str:
    if not charge:
        return ""
    sign = "+" if charge > 0 else "-"
    return sign if abs(charge) == 1 else f"{abs(charge)}{sign}"


def atom_option(atom_id: int, symbol: str, charge: int = 0) -> dict:
    """A dmc select option for an atom (dmc select values are strings)."""
    return {
        "value": str(atom_id),
        "label": f"{atom_id}: {symbol}{_charge_label(charge)}",
    }


def stk_atom_options(mol: stk.Molecule) -> list[dict]:
    """Options for the atoms of an stk molecule."""
    return [
        atom_option(atom.get_id(), atom.__class__.__name__, atom.get_charge())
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
