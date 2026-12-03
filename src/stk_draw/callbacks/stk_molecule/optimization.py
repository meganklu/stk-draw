"""
stk Molecule Optimization Callbacks
===================================


Callbacks for optimizing the stk molecule.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
)
from stk_utils.stk_dict import mol_to_dict, mol_from_dict
from components.common.notification import notify
import stko


@callback(
    Output("mol-optimize-dropdown", "disabled"),
    Output("mol-optimize-dropdown-button", "disabled"),
    Input("mol", "data")
)
def enable_optimize(mol_data):
    if mol_data:
        return False, False
    return True, True


@callback(
    Output("mol-optimize-tooltip", "disabled"),
    Input("mol-optimize-dropdown", "disabled"),
)
def enable_optimize_tooltip(disabled):
    return not disabled


@callback(
    Output("mol-optimizer", "data", allow_duplicate=True),
    Input("mol-collapser-button", "n_clicks"),
    prevent_initial_call=True,
)
def set_optimizer_collapser(n_clicks):
    return "collapser"


@callback(
    Output("mol-optimizer", "data", allow_duplicate=True),
    Input("mol-mchammer-button", "n_clicks"),
    prevent_initial_call=True,
)
def set_optimizer_mchammer(n_clicks):
    return "mchammer"


@callback(
    Output("mol", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("mol-gfnff-button", "n_clicks"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def optimize_gfnff(n_clicks, mol_data):
    mol = mol_from_dict(mol_data)
    gfnff = stko.OptimizerSequence(
        stko.GFNFFTopo(
            version="harmonic2020",
            charge=6,  # TODO: check optimization parameters
            solvent="dmso",
            square_planar=True,
        ),
        stko.GFNFFTopo(
            version="conformer2020",
            charge=6,
            solvent="dmso",
            square_planar=True,
        ),
    )
    mol_optimized = gfnff.optimize(mol)
    if mol_optimized:
        return mol_to_dict(mol_optimized), notify(
            "Molecule optimized with GFN-FF", "success", duration=3000
        )
