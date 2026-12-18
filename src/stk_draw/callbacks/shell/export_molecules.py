"""
Export Molecules Callbacks
==========================


Callbacks for the export molecules modal, opened by the rail's export
molecules button. The molecule and building blocks are written with the stk
writer of the selected file type.
"""

from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
)
from dash.exceptions import PreventUpdate
import dash_mantine_components as dmc

from callbacks.stk_molecule.export import MOL_WRITERS
from components.common.notification import notify
from stk_utils.stk_dict import mol_from_dict
from utils.zip import zip_download


@callback(
    Output("export-molecules-modal", "opened", allow_duplicate=True),
    Output("export-molecules-mol-checkbox", "checked"),
    Output("export-molecules-mol-checkbox", "disabled"),
    Output("export-molecules-bb-checkboxes", "children"),
    Output("export-molecules-bbs", "value", allow_duplicate=True),
    Output("export-molecules-bbs-checkbox", "disabled"),
    Input("rail-export-molecules-button", "n_clicks"),
    State("mol", "data"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def open_export_molecules_modal(n_clicks, mol_data, bb_data):
    """Offer the molecule and a checkbox per building block. Everything that
    can be exported starts selected, and building blocks without atoms
    can't be."""
    has_mol = bool(mol_data)
    bb_data = bb_data or []
    with_atoms = [bb["name"] for bb in bb_data if bb["mol"]]
    return (
        True,
        has_mol,
        not has_mol,
        [
            dmc.Checkbox(
                value=bb["name"],
                label=bb["name"],
                disabled=not bb["mol"],
            )
            for bb in bb_data
        ],
        with_atoms,
        not with_atoms,
    )


@callback(
    Output("export-molecules-bbs", "value", allow_duplicate=True),
    Output("export-molecules-bbs-checkbox", "checked"),
    Output("export-molecules-bbs-checkbox", "indeterminate"),
    Input("export-molecules-bbs-checkbox", "checked"),
    Input("export-molecules-bbs", "value"),
    State("bbs", "data"),
    prevent_initial_call=True,
)
def select_all_bbs(all_checked, selected, bb_data):
    """The "All building blocks" checkbox selects or clears every building
    block with atoms, and shows whether all or only some are selected."""
    with_atoms = [bb["name"] for bb in bb_data or [] if bb["mol"]]
    if ctx.triggered_id == "export-molecules-bbs-checkbox":
        selected = with_atoms if all_checked else []
    count = len(selected or [])
    every = bool(with_atoms) and count == len(with_atoms)
    return selected, every, 0 < count < len(with_atoms)


@callback(
    Output("export-molecules-button", "disabled"),
    Output("export-molecules-button", "children"),
    Output("export-molecules-tooltip", "disabled"),
    Input("export-molecules-mol-checkbox", "checked"),
    Input("export-molecules-bbs", "value"),
    Input("export-molecules-type-select", "value"),
)
def show_export_molecules_button(mol_checked, selected_bbs, extension):
    """Name the file type the export makes."""
    count = int(bool(mol_checked)) + len(selected_bbs or [])
    if count == 0:
        return True, "Export", False
    if count == 1:
        return False, f"Export molecule (.{extension})", True
    return False, "Export molecules (.zip)", True


@callback(
    Output("export-molecules-download", "data"),
    Output("export-molecules-modal", "opened", allow_duplicate=True),
    Input("export-molecules-button", "n_clicks"),
    State("export-molecules-mol-checkbox", "checked"),
    State("export-molecules-bbs", "value"),
    State("export-molecules-type-select", "value"),
    State("mol", "data"),
    State("bbs", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_molecules(
    n_clicks, mol_checked, selected_bbs, extension, mol_data, bb_data, graph_data
):
    writer = MOL_WRITERS[extension]()
    # File name -> molecule; the molecule's name matches its card's export
    molecules = {}
    if mol_checked and mol_data:
        molecules[f"{graph_data['name']}_molecule.{extension}"] = mol_data
    for bb in bb_data or []:
        if bb["name"] in (selected_bbs or []) and bb["mol"]:
            molecules[f"{bb['name']}.{extension}"] = bb["mol"]
    if not n_clicks or not molecules:
        raise PreventUpdate

    files = {
        filename: writer.to_string(mol_from_dict(data))
        for filename, data in molecules.items()
    }
    if len(files) == 1:
        [(filename, content)] = files.items()
        return dict(content=content, filename=filename), False
    return (
        zip_download(files, f"{graph_data['name']}_molecules.zip"),
        False,
    )


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("export-molecules-download", "data"),
    prevent_initial_call=True,
)
def export_molecules_message(export_data):
    filename = export_data["filename"]
    noun = "molecules" if filename.endswith(".zip") else "molecule"
    return notify(
        f"Exported {noun} to file {filename}",
        "success",
        duration=3000,
    )
