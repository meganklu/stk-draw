"""
GFN-FF
======


stko's GFN-FF, run on the built molecule.
Runs a sequence (harmonic stage to pull long bonds in then full GFN-FF).
"""

import stk
import stko

from stko_utils.base import DerivedParameter, OptimizationMethod, Parameter


def molecule_charge(mol: stk.Molecule) -> int:
    return int(sum(atom.get_charge() for atom in mol.get_atoms()))


# Implicit solvents parametrized for GFN-FF (ALPB).
# https://github.com/conradhuebler/curcuma/blob/master/docs/SOLVATION.md
# An unknown solvent name stops the whole Python process inside the gfnff
# library, so only these values are ever passed to it.
VACUUM = "vacuum"
SOLVENTS = (
    (VACUUM, "None (vacuum)"),
    ("acetone", "Acetone"),
    ("acetonitrile", "Acetonitrile"),
    ("aniline", "Aniline"),
    ("benzaldehyde", "Benzaldehyde"),
    ("benzene", "Benzene"),
    ("ch2cl2", "Dichloromethane (CH2Cl2)"),
    ("chcl3", "Chloroform (CHCl3)"),
    ("cs2", "Carbon disulfide (CS2)"),
    ("dioxane", "Dioxane"),
    ("dmf", "DMF"),
    ("dmso", "DMSO"),
    ("ethanol", "Ethanol"),
    ("ether", "Diethyl ether"),
    ("ethylacetate", "Ethyl acetate"),
    ("furane", "Furan"),
    ("hexadecane", "Hexadecane"),
    ("hexane", "Hexane"),
    ("methanol", "Methanol"),
    ("nitromethane", "Nitromethane"),
    ("octanol", "Octanol"),
    ("woctanol", "Octanol (wet)"),
    ("phenol", "Phenol"),
    ("thf", "THF"),
    ("toluene", "Toluene"),
    ("water", "Water"),
)


def make_gfnff(params: dict, derived: dict):
    """Harmonic GFN-FF to pull long bonds in then full GFN-FF."""
    solvent = "" if params["solvent"] == VACUUM else params["solvent"]
    shared = {
        "charge": derived["charge"],
        "solvent": solvent,
        "fmax": params["fmax"],
        "max_steps": params["max_steps"],
        "max_step": params["max_step"],
        "square_planar": params["square_planar"],
    }
    return stko.OptimizerSequence(
        stko.GFNFFTopo(version="harmonic2020", **shared),
        stko.GFNFFTopo(version="conformer2020", **shared),
    )


GFNFF = OptimizationMethod(
    key="gfnff",
    label="GFN-FF",
    description=(
        "Uses GFN-FF with the molecule’s own bonds as its topology. Performs Harmonic GFN-FF to pull long bonds in directly, then full GFN-FF. Runs on the constructed molecule (stko)."
    ),
    stage="molecule",
    parameters=(
        Parameter("solvent", "Solvent", "select", "dmso",
                  "Implicit solvent.", options=SOLVENTS),
        Parameter("fmax", "Max force (eV/Å)", "float", 0.05,
                  "Convergence criterion: the largest force on any atom.",
                  min=0.0001, step=0.01),
        Parameter("max_steps", "Max steps", "int", 5000,
                  "The maximum number of optimization steps.",
                  min=1, step=100),
        Parameter("max_step", "Max step (Å)", "float", 0.2,
                  "The largest distance any atom may move in one step.",
                  min=0.001, step=0.05),
        Parameter("square_planar", "Square planar", "bool", True,
                  "If True, square-planar Pd and Pt are kept square planar with flat-bottom angle restraints (cis within 20° of 90°, trans within 20° of 180°). Without this, they relax towards tetrahedral, as GFN-FF, a force field, does not explicitly calculate their electronic structure."),
    ),
    derived_parameters=(
        DerivedParameter("charge", "Charge",
                         "Formal molecular charge.",
                         molecule_charge),
    ),
    make_optimizer=make_gfnff,
)
