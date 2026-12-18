"""
Building Block Library Callbacks
================================


Callbacks for the molecule card's add to building block library button.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    Patch,
)
from dash.exceptions import PreventUpdate
from stk_utils.building_blocks import unique_bb_name, SOURCE_FILE
from components.common.notification import notify


@callback(
    Output("mol-add-to-bb-library-button", "disabled"),
    Input("mol", "data"),
)
def disable_mol_add_to_bb_library(mol_data):
    return not (mol_data and mol_data.get("atomlite"))


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("bb-selected", "data", allow_duplicate=True),
    Output("bb-tabs", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("mol-add-to-bb-library-button", "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def mol_add_to_bb_library(n_clicks, mol_data, graph_data, bb_data):
    if not n_clicks:
        raise PreventUpdate
    bb_data = bb_data or []
    names = {bb["name"] for bb in bb_data}

    # Prefer the graph's name
    # Add number to make unique bb name if it is
    # already used by another building block
    graph_name = ((graph_data or {}).get("name") or "").strip()
    name = graph_name if graph_name and graph_name not in names else unique_bb_name(bb_data, base=graph_name)

    new_bb = {
        "name": name,
        "mol": {
            "atomlite": mol_data["atomlite"],
            "functional_groups": mol_data.get("functional_groups"),
            "placer_ids": mol_data.get("placer_ids"),
        },
        # Inactive so the new building block does not change the current
        # molecule (unassigned construction uses every active building block)
        "active": False,
        # Keeps the constructed geometry (not rebuilt from SMILES)
        "source": SOURCE_FILE,
    }
    bb_patch = Patch()
    bb_patch.append(new_bb)

    message = f"Added molecule to building block library as {name}"
    if graph_name and name != graph_name:
        message += f" (a building block named {graph_name} already exists)"
    return bb_patch, str(len(bb_data)), "edit-bb", notify(message, "success", duration=3000)
