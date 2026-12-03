"""
Building Block Conformer Callbacks
==================================


Callbacks for generating new building block conformers.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    Patch,
)
from dash.exceptions import PreventUpdate
from rdkit import Chem
from rdkit.Chem import AllChem
import atomlite
from stk_utils.stk_dict import (
    rdkit_mol_from_dict,
)
from components.common.notification import notify, update_notification


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output("bb-random-seed", "data", allow_duplicate=True),
    Input("bb-new-conformer-button", "n_clicks"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    State("bb-random-seed", "data"),
    State("last-notification", "data"),
    prevent_initial_call=True,
)
def new_conformer(n_clicks, selected_bb, bb_data, random_seed, last_notification):
    if not selected_bb:
        raise PreventUpdate
    i = int(selected_bb)
    if not bb_data[i]["mol"]:
        raise PreventUpdate  # no atoms to generate a conformer for
    rdkit_mol = rdkit_mol_from_dict(bb_data[i]["mol"])
    Chem.SanitizeMol(rdkit_mol)

    # TODO: change this from stk code
    params = AllChem.ETKDGv2()
    params.randomSeed = random_seed
    if AllChem.EmbedMolecule(rdkit_mol, params) == -1:
        raise RuntimeError(
            f"Embedding with seed value of {random_seed} failed."
        )
    AllChem.Kekulize(rdkit_mol)

    bb_patch = Patch()
    bb_patch[i]["mol"]["atomlite"] = atomlite.json_from_rdkit(rdkit_mol)

    message = f"Generated new conformer for building block {bb_data[i]["name"]}"
    if last_notification and message in last_notification["message"]:
        split = last_notification["message"].split("(")
        if len(split) <= 1:
            count = 1
        else:
            count = int(split[1].strip("x)"))
        count += 1
        message += f" (x{count})"
        notification = update_notification(
            notification=last_notification,
            message=message,
            color="success"
        )
    else:
        notification = notify(f"Generated new conformer for building block {bb_data[i]["name"]}", "success", duration=3000)

    return (
        bb_patch,
        notification,
        random_seed + 1
    )


@callback(
    Output("bb-random-seed", "data", allow_duplicate=True),
    Input("bb-selected", "data"),
    prevent_initial_call=True,
)
def reset_random_seed(selected_bb):
    return 0
