"""
Optimization Method Registry
============================


The optimization methods offered in the molecule card, in menu order.
Each method has its own module in this package (see ``base.py``).
"""

from stko_utils.base import OptimizationMethod
from stko_utils.collapser import COLLAPSER
from stko_utils.gfnff import GFNFF
from stko_utils.mchammer import MCHAMMER
from stko_utils.rdkit_optimizers import ETKDG, METAL_OPTIMIZER, MMFF, UFF

OPTIMIZATION_METHODS: dict[str, OptimizationMethod] = {
    method.key: method
    for method in (
        COLLAPSER,
        MCHAMMER,
        GFNFF,
        METAL_OPTIMIZER,
        UFF,
        MMFF,
        ETKDG,
    )
}
