"""
stk Molecule Export Callbacks
=============================


The stk writers for exporting molecules, used by the rail's export molecules
modal (callbacks/shell/export_molecules.py).
"""

import stk


# Keys must match MOL_EXPORT_FORMATS in components/stk_molecule/menu.py
MOL_WRITERS = {
    "mol": stk.MolWriter,
    "xyz": stk.XyzWriter,
    "pdb": stk.PdbWriter,
}
