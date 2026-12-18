"""
stk Molecule Construction Callbacks
===================================


Callbacks for building the stk molecule from the topology graph and
building blocks.
"""

from dash import (
    callback,
    html,
    Input,
    Output,
    State,
    ctx,
    no_update,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import mol_to_dict
from stk_utils.build import BuildError, build
from components.common.notification import alert
from callbacks.stk_molecule.optimization import optimization_canceled
import stk


@callback(
    Output("mol", "data", allow_duplicate=True),
    Output("mol-alert", "children"),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("mol-optimizer", "data", allow_duplicate=True),
    Output("open-molecule", "data", allow_duplicate=True),
    Input("graph", "data"),
    Input("bbs", "data"),
    State("mol-optimizer", "data"),
    State("graph-drag-info", "data"),
    State("mol", "data"),
    State("open-molecule", "data"),
    # Build on page load
    prevent_initial_call="initial_duplicate",
)
def build_mol(graph_data, bb_data, request, drag, mol_data, opened_mol):
    if ctx.triggered_id is None and mol_data:
        # Keep stored molecule loaded with page
        raise PreventUpdate
    if drag and drag["dragging"]:
        raise PreventUpdate  # only rebuild after vertex dragging is complete

    notifications = no_update
    cleared_request = no_update
    if request:
        # The running optimization was for the old molecule
        # Clearing the request drops its result when it arrives
        notifications = optimization_canceled(request, "the molecule was rebuilt")
        cleared_request = None

    if opened_mol and opened_mol["graph"] == graph_data:
        # An opened molecule (callbacks/shell/open.py), which may have been
        # optimized, replaces the one built from its graph
        return opened_mol["mol"], None, notifications, cleared_request, None

    mol = None
    error = None
    try:
        mol = build(graph_data, bb_data, stk.NullOptimizer())
    except BuildError as e:
        error = alert(str(e), e.color)
    except ValueError as e:
        error = alert(str(e), "danger")
    except Exception as e:
        error = alert(
            [
                "Unable to build ",
                html.I("stk"),
                f" molecule: {type(e).__name__}: {e}",
            ],
            "danger",
        )

    return (
        None if mol is None else mol_to_dict(mol),
        error,
        notifications,
        cleared_request,
        no_update,
    )
