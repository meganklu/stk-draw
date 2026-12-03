"""
Collapser
=========


stk's Collapser, run while the molecule is built.
"""

import stk

from stko_utils.base import OptimizationMethod, Parameter


COLLAPSER = OptimizationMethod(
    key="collapser",
    label="Collapser",
    description=(
        "Performs rigid-body collapse of molecules to decrease enlarged bonds. Runs while the molecule is built (stk)."
    ),
    stage="build",
    parameters=(
        Parameter("step_size", "Step size", "float", 0.1,
                  "The relative size of the step to take during collapse.",
                  min=0.001, step=0.01),
        Parameter("distance_threshold", "Distance threshold (Å)", "float", 1.5,
                  "Distance between distinct building blocks to use as threshold for halting collapse.",
                  min=0.1, step=0.1),
        Parameter("scale_steps", "Scale steps", "bool", True,
                  "Whether to scale the step of each distict building block by their relative distance from the molecules centroid."),
    ),
    make_optimizer=lambda params, derived: stk.Collapser(**params),
)
