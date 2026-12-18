from dash import dcc, html
import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip
from components.stk_molecule.menu import MOL_EXPORT_FORMATS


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


# Opened by the rail's export molecules button. The building blocks and
# molecule options are set each time it opens
# (callbacks/shell/export_molecules.py)
export_molecules_modal = dmc.Modal(
    [
        dmc.Stack(
            [
                dmc.Checkbox(
                    id="export-molecules-mol-checkbox",
                    label="Molecule",
                ),
                # Checked when every building block is, and indeterminate
                # when only some are
                dmc.Checkbox(
                    id="export-molecules-bbs-checkbox",
                    label="Building blocks",
                ),
                dmc.CheckboxGroup(
                    # Filled with a checkbox per building block
                    dmc.Stack(id="export-molecules-bb-checkboxes", gap="sm"),
                    id="export-molecules-bbs",
                    value=[],
                    pl="xl",
                    **{"aria-label": "Building blocks"},
                ),
            ],
            gap="sm",
            mt="xs",
        ),
        dmc.Group(
            [
                dmc.Select(
                    id="export-molecules-type-select",
                    data=[
                        {"value": extension, "label": f".{extension}"}
                        for extension in MOL_EXPORT_FORMATS
                    ],
                    value=next(iter(MOL_EXPORT_FORMATS)),
                    allowDeselect=False,
                    w="6rem",
                    **{"aria-label": "File type"},
                ),
                # Disabled while no molecule is selected
                with_tooltip(
                    dmc.Button(
                        "Export",
                        id="export-molecules-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="export-molecules-tooltip",
                    label="Select molecules to export",
                ),
            ],
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="export-molecules-modal",
    title="Export molecules",
    size="sm",
    opened=False,
    centered=True,
)


# Kept outside the modal, which unmounts its contents when closed
export_molecules_downloads = dcc.Download(id="export-molecules-download")


# Opened by the rail's save button (and ⌘S). Its options are set each time
# it opens (callbacks/shell/save.py)
save_modal = dmc.Modal(
    [
        dmc.Stack(
            [
                dmc.Checkbox(id="save-graph-checkbox", label="Topology graph"),
                # Checked when every building block is, and indeterminate
                # when only some are
                dmc.Checkbox(id="save-bbs-checkbox", label="Building blocks"),
                dmc.CheckboxGroup(
                    # Filled with a checkbox per building block
                    dmc.Stack(id="save-bb-checkboxes", gap="sm"),
                    id="save-bbs",
                    value=[],
                    pl="xl",
                    **{"aria-label": "Building blocks"},
                ),
                dmc.Checkbox(id="save-mol-checkbox", label="Molecule"),
            ],
            gap="sm",
            mt="xs",
        ),
        dmc.Group(
            [
                # Disabled while nothing is selected
                with_tooltip(
                    dmc.Button(
                        "Save",
                        id="save-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="save-tooltip",
                    label="Select items to save",
                ),
            ],
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="save-modal",
    title="Save",
    size="sm",
    opened=False,
    centered=True,
)


# Kept outside the modal, which unmounts its contents when closed
save_download = dcc.Download(id="save-download")
