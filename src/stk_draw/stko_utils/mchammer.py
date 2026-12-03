"""
MCHammer
========


stk's MCHammer, run while the molecule is built.
"""

import stk

from stko_utils.base import RANDOM_SEED_MAX, OptimizationMethod, Parameter


MCHAMMER = OptimizationMethod(
    key="mchammer",
    label="MCHammer",
    description=(
        "Performs Monte Carlo optimisation of long-bonds in molecules. Runs while the molecule is built (stk)."
    ),
    stage="build",
    parameters=(
        Parameter("step_size", "Step size", "float", 0.25,
                  "The relative size of the step to take during step.",
                  min=0.001, step=0.05),
        Parameter("target_bond_length", "Target bond length (Å)", "float", 1.2,
                  "Target equilibrium bond length for long bonds to minimize to.",
                  min=0.1, step=0.1),
        Parameter("num_steps", "Number of steps", "int", 500,
                  "Number of MC moves to perform.", min=1, step=1),
        Parameter("bond_epsilon", "Bond epsilon", "float", 50,
                  "Value of epsilon used in the bond potential in MC moves. Determines strength of the bond potential.", min=0, step=1),
        Parameter("nonbond_epsilon", "Nonbond epsilon", "float", 20,
                  "Value of epsilon used in the nonbond potential in MC moves. Determines strength of the nonbond potential. Larger values lead to a larger building block repulsion.", min=0, step=1),
        Parameter("nonbond_sigma", "Nonbond sigma", "float", 1.2,
                  "Value of sigma used in the nonbond potential in MC moves. Larger values lead to building block repulsion at larger distances.", min=0, step=0.1),
        Parameter("nonbond_mu", "Nonbond mu", "float", 3,
                  "Value of mu used in the nonbond potential in MC moves. Determines the steepness of the nonbond potential.", min=0, step=0.5),
        Parameter("beta", "Beta", "float", 2,
                  "Value of beta used in the in MC moves. Beta takes the place of the inverse Boltzmann temperature.", min=0, step=0.5),
        Parameter("random_seed", "Random seed", "int", 1000,
                  "Random seed to use for MC algorithm.",
                  min=0, max=RANDOM_SEED_MAX, step=1),
    ),
    make_optimizer=lambda params, derived: stk.MCHammer(**params),
)
