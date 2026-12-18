"""
Molecule Writers
================


The file types molecules can be exported as (the rail's export molecules
modal): file extension -> stk writer.
"""

import stk


MOL_WRITERS = {
    "mol": stk.MolWriter,
    "xyz": stk.XyzWriter,
    "pdb": stk.PdbWriter,
}
