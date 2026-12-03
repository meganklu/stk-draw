"""
Building Block File Callbacks
=============================


Callbacks for opening building block molecules from files.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
    Patch,
    ALL,
)
from dash.exceptions import PreventUpdate
from stk_utils.building_blocks import SOURCE_FILE
from stk_utils.stk_dict import mol_from_file, mol_to_dict
from components.common.notification import notify
import base64


@callback(
    Output("bbs", "data", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Output({"type": "bb-upload", "index": ALL}, "contents"),
    Input({"type": "bb-upload", "index": ALL}, "contents"),
    State({"type": "bb-upload", "index": ALL}, "filename"),
    State("bb-selected", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def open_bb_from_file(all_contents, all_filenames, selected_bb, bb_data):
    """Shared by every ``bb_upload`` upload.

    Replaces the selected building block's molecule (and its functional
    groups, whose atoms no longer exist) with the file's.
    """
    contents, filename = next(
        ((c, f) for c, f in zip(all_contents, all_filenames) if c),
        (None, None),
    )
    if not contents or not selected_bb:
        raise PreventUpdate
    # Clear every upload so the same file can be opened again
    cleared = [None] * len(all_contents)
    i = int(selected_bb)
    bb = bb_data[i]
    content_type, content_string = contents.split(",")
    try:
        mol = mol_to_dict(mol_from_file(base64.b64decode(content_string)))
    except Exception:
        return (
            no_update,
            notify(f"Unable to open file {filename}", "danger", duration=4000),
            cleared,
        )
    bb_patch = Patch()
    bb_patch[i]["mol"] = mol
    bb_patch[i]["source"] = SOURCE_FILE
    if not bb["mol"]:
        # As when atoms are added in the editor
        bb_patch[i]["active"] = True
    return (
        bb_patch,
        notify(f"Opened building block {bb['name']} from file {filename}", "success", duration=3000),
        cleared,
    )
