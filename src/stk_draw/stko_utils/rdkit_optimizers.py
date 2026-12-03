"""
RDKit Optimizers
================


stko's optimizers built on RDKit, run on the built molecule.
"""

import stko

from stko_utils.base import RANDOM_SEED_MAX, OptimizationMethod, Parameter


IGNORE_INTER_INTERACTIONS = Parameter(
    "ignore_inter_interactions", "Ignore interfragment interactions", "bool", True,
    "If true, nonbonded terms between fragments will not be added to the forcefield.",
)


METAL_OPTIMIZER = OptimizationMethod(
    key="metal",
    label="Metal optimizer",
    noun="metal optimizer",
    description=(
        "Applies forcefield optimizers in rdkit that can handle metals. Runs on the constructed molecule (stko)."
    ),
    stage="molecule",
    parameters=(
        Parameter("metal_binder_distance", "Metal–binder distance (Å)", "float", 1.6,
                  "Target distance for metal-ligand bonds.",
                  min=0.1, step=0.1),
        Parameter("metal_binder_forceconstant", "Metal–binder force constant",
                  "float", 100.0,
                  "Force constant to use for restricted metal-ligand bonds.", min=0, step=10),
        Parameter("max_iterations", "Max iterations", "int", 500,
                  "Number of iteractions to run.", min=1, step=100),
    ),
    make_optimizer=lambda params, derived: stko.MetalOptimizer(**params),
)


UFF = OptimizationMethod(
    key="uff",
    label="UFF",
    description="Uses the UFF force field in rdkit to optimize molecules. Runs on the constructed molecule (stko).",
    stage="molecule",
    parameters=(IGNORE_INTER_INTERACTIONS,),
    make_optimizer=lambda params, derived: stko.UFF(**params),
)


MMFF = OptimizationMethod(
    key="mmff",
    label="MMFF",
    description="Uses the MMFF force field in rdkit to optimize molecules. Runs on the constructed molecule (stko).",
    stage="molecule",
    parameters=(IGNORE_INTER_INTERACTIONS,),
    make_optimizer=lambda params, derived: stko.MMFF(**params),
)


ETKDG = OptimizationMethod(
    key="etkdg",
    label="ETKDG",
    description="Uses ETKDG v2 algorithm in rdkit to optimize a structure. Runs on the constructed molecule (stko).",
    stage="molecule",
    parameters=(
        Parameter("random_seed", "Random seed", "int", 28,
                  "The random seed to use.",
                  min=0, max=RANDOM_SEED_MAX, step=1),
    ),
    make_optimizer=lambda params, derived: stko.ETKDG(**params),
)
