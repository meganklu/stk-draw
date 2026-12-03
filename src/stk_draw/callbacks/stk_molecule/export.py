"""
stk Molecule Export Callbacks
=============================


Callbacks for exporting the stk molecule to files and graphics.
"""

from dash import (
    callback,
    clientside_callback,
    Input,
    Output,
    State,
    ctx,
    ClientsideFunction,
    ALL,
)
from dash.exceptions import PreventUpdate
from stk_utils.stk_dict import mol_from_dict
from components.common.notification import notify
import stk


# Keys must match MOL_EXPORT_FORMATS in components/stk_molecule/menu.py
MOL_WRITERS = {
    "mol": stk.MolWriter,
    "xyz": stk.XyzWriter,
    "pdb": stk.PdbWriter,
}


@callback(
    Output({"type": "mol-export-button", "index": ALL}, "disabled"),
    Output("mol-export-png-button", "disabled"),
    Input("mol", "data"),
    State({"type": "mol-export-button", "index": ALL}, "id"),
)
def enable_export_mol(mol_data, export_button_ids):
    disabled = not mol_data
    return [disabled] * len(export_button_ids), disabled


@callback(
    Output("mol-file-download", "data", allow_duplicate=True),
    Input({"type": "mol-export-button", "index": ALL}, "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_mol(n_clicks, mol_data, graph_data):
    # Ignore the initial render, where no button has been clicked
    if not ctx.triggered_id or not any(n_clicks):
        raise PreventUpdate
    extension = ctx.triggered_id["index"]
    mol = mol_from_dict(mol_data)
    writer = MOL_WRITERS[extension]()
    return dict(
        content=writer.to_string(mol),
        filename=f"{graph_data['name']}_molecule.{extension}",
    )


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("mol-file-download", "data"),
    prevent_initial_call=True,
)
def export_mol_message(export_data):
    return notify(
        f"Exported stk molecule to file {export_data['filename']}",
        "success",
        duration=3000,
    )


clientside_callback(
    ClientsideFunction(namespace="export", function_name="export_graphics"),
    Input("mol-export-png-button", "n_clicks"),
    State("mol-view", "id"),
    State("graph", "data"),
    prevent_initial_call=True,
)


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("mol-png-download", "data"),
    prevent_initial_call=True,
)
def export_png_message(export_data):
    return notify(
        f"Exported stk molecule to file {export_data['filename']}",
        "success",
        duration=6000,
    )
