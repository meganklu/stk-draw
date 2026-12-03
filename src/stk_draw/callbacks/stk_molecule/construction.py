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
    no_update,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import mol_to_dict
from stk_utils.building_blocks import bbs_from_data
from topology_types.registry import TOPOLOGY_TYPES
from components.common.notification import notify
import stk


@callback(
    Output("mol", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("mol-optimizer", "data", allow_duplicate=True),
    Input("graph", "data"),
    Input("bbs", "data"),
    Input("mol-optimizer", "data"),
    State("graph-drag-info", "data"),
    prevent_initial_call=True,
)
def build_mol(graph_data, bb_data, optimizer, drag):
    if drag and drag["dragging"]:
        raise PreventUpdate  # only rebuild after vertex dragging is complete

    topology_type = TOPOLOGY_TYPES.get(graph_data["type"])
    if topology_type is None:
        return (
            None,
            notify("Select a topology graph type", "danger", duration=6000),
            no_update,
        )
    if not topology_type.supported:
        # Nothing to build until the type has a molecule builder
        return None, no_update, no_update
    if not graph_data["vertices"]:
        return None, notify("Add vertices to the graph", "warning", duration=4000), no_update

    try:
        building_blocks = bbs_from_data(bb_data, graph_data)
    except ValueError as e:
        return None, notify(str(e), "danger", duration=6000), no_update

    stk_optimizer = stk.NullOptimizer()
    notification = no_update
    if optimizer == "collapser":
        stk_optimizer = stk.Collapser()
        notification = notify("Molecule optimized with Collapser", "success", duration=3000)
    elif optimizer == "mchammer":
        stk_optimizer = stk.MCHammer()
        notification = notify("Molecule optimized with MCHammer", "success", duration=3000)

    try:
        mol = topology_type.build_molecule(
            graph_data, building_blocks, stk_optimizer
        )
    except ValueError as e:
        return None, notify(str(e), "danger", duration=6000), no_update
    except Exception as e:
        return (
            None,
            notify(
                f"Unable to build stk molecule: {type(e).__name__}: {e}",
                "danger",
                duration=6000,
            ),
            no_update,
        )

    return mol_to_dict(mol), notification, None
