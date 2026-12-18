"""
Export Images Callbacks
=======================


Callbacks for the export images modal, opened by the rail's image button.
Images are captured from the views in the browser (assets/export.js).
"""

import base64

from dash import (
    callback,
    clientside_callback,
    ClientsideFunction,
    Input,
    Output,
    State,
)
from dash.exceptions import PreventUpdate

from components.common.notification import notify
from utils.zip import zip_download


@callback(
    Output("export-images-modal", "opened", allow_duplicate=True),
    Output("export-images-checkboxes", "value"),
    Output("export-images-graph-checkbox", "disabled"),
    Output("export-images-mol-checkbox", "disabled"),
    Input("rail-export-images-button", "n_clicks"),
    State("graph", "data"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def open_export_images_modal(n_clicks, graph_data, mol_data):
    """Offer the images that can be exported, all selected."""
    has_graph = bool(graph_data["type"] and graph_data["vertices"])
    has_mol = bool(mol_data)
    return (
        True,
        [value for value, available in (("graph", has_graph), ("mol", has_mol)) if available],
        not has_graph,
        not has_mol,
    )


@callback(
    Output("export-images-button", "disabled"),
    Output("export-images-button", "children"),
    Output("export-images-tooltip", "disabled"),
    Input("export-images-checkboxes", "value"),
)
def show_export_images_button(selected):
    """Name the file type the export makes."""
    count = len(selected or [])
    if count == 0:
        return True, "Export", False
    if count == 1:
        return False, "Export image (.png)", True
    return False, "Export images (.zip)", True


clientside_callback(
    ClientsideFunction(namespace="export", function_name="export_images"),
    Output("export-images-modal", "opened", allow_duplicate=True),
    Input("export-images-button", "n_clicks"),
    State("export-images-checkboxes", "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)


@callback(
    Output("export-images-download", "data", allow_duplicate=True),
    Input("export-images-captured", "data"),
    prevent_initial_call=True,
)
def zip_images(captured):
    if not captured:
        raise PreventUpdate
    files = {
        name: base64.b64decode(content)
        for name, content in captured["files"].items()
    }
    return zip_download(files, captured["filename"])


@callback(
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("export-images-download", "data"),
    prevent_initial_call=True,
)
def export_images_message(export_data):
    return notify(
        f"Exported images to file {export_data['filename']}",
        "success",
        duration=3000,
    )
