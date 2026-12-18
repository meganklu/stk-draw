from dash import dcc, html
import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip


# Images that can be exported: checkbox value -> label. Each value is its
# view's id prefix ("<value>-view"), which assets/export.js captures
EXPORT_IMAGES = {
    "graph": "Topology graph",
    "mol": "Molecule",
}


# Opened by the rail's image button. Image options are set each
# time it opens (callbacks/shell/export_images.py)
export_images_modal = dmc.Modal(
    [
        dmc.CheckboxGroup(
            dmc.Stack(
                [
                    dmc.Checkbox(
                        id=f"export-images-{value}-checkbox",
                        value=value,
                        label=label,
                    )
                    for value, label in EXPORT_IMAGES.items()
                ],
                gap="sm",
                mt="xs",
            ),
            id="export-images-checkboxes",
            value=[],
        ),
        dmc.Group(
            [
                # Disabled while no image is selected
                with_tooltip(
                    dmc.Button(
                        "Export",
                        id="export-images-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="export-images-tooltip",
                    label="Select images to export",
                ),
            ],
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="export-images-modal",
    title="Export images",
    size="sm",
    opened=False,
    centered=True,
)


# Kept outside the modal, which unmounts its contents when closed
export_images_downloads = html.Div(
    [
        dcc.Download(id="export-images-download"),
        # Images captured from the views, zipped on the server when there is
        # more than one: {"files": {file name: base64 PNG}, "filename": str}
        dcc.Store(id="export-images-captured", data=None),
    ]
)
