"""
stk Molecule Construction Callbacks
===================================


Callbacks for building the stk molecule from the topology graph and
building blocks.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    ctx,
    no_update,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import mol_to_dict
from stk_utils.build import BuildError, build
from components.common.notification import notify
from callbacks.stk_molecule.optimization import optimization_canceled
import stk


@callback(
    Output("mol", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("mol-optimizer", "data", allow_duplicate=True),
    Input("graph", "data"),
    Input("bbs", "data"),
    State("mol-optimizer", "data"),
    State("graph-drag-info", "data"),
    State("mol", "data"),
    # Build on page load
    prevent_initial_call="initial_duplicate",
)
def build_mol(graph_data, bb_data, request, drag, mol_data):
    if ctx.triggered_id is None and mol_data:
        # Keep stored molecule loaded with page
        raise PreventUpdate
    if drag and drag["dragging"]:
        raise PreventUpdate  # only rebuild after vertex dragging is complete

    notifications = []
    try:
        mol = build(graph_data, bb_data, stk.NullOptimizer())
    except BuildError as e:
        mol = None
        notifications = notify(str(e), e.color, duration=e.duration)
    except ValueError as e:
        mol = None
        notifications = notify(str(e), "danger", duration=6000)
    except Exception as e:
        mol = None
        notifications = notify(
            f"Unable to build stk molecule: {type(e).__name__}: {e}",
            "danger",
            duration=6000,
        )

    cleared_request = no_update
    if request:
        # The running optimization was for the old molecule
        # Clearing the request drops its result when it arrives
        notifications = (
            optimization_canceled(request, "the molecule was rebuilt") + notifications
        )
        cleared_request = None

    return (
        None if mol is None else mol_to_dict(mol),
        notifications or no_update,
        cleared_request,
    )
