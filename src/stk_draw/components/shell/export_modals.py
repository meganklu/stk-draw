"""
Export Modals
=============


The modals the rail's export buttons open: stk code, images, and molecules.
"""

from dash import dcc, html
import dash_mantine_components as dmc

from components.common.cards import bbs_card, part_card, part_cards
from components.common.tooltip import with_tooltip
from stk_utils.writers import MOL_WRITERS


# Images that can be exported: checkbox value -> label. Each value is its
# view's id prefix ("<value>-view"), which assets/export.js captures
EXPORT_IMAGES = {
    "graph": "Topology graph",
    "mol": "Molecule",
}


# Opened by the rail's code button (callbacks/shell/export_stk_code.py)
export_stk_code_modal = dmc.Modal(
    [
        dmc.Group(
            children=[
                dmc.Button(
                    html.Span(["Export ", html.I("stk"), " code (.py)"]),
                    id="export-stk-code-button",
                    n_clicks=0,
                ),
            ],
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        dmc.CodeHighlight(
            code="",
            id="export-stk-code-highlight",
            language="python",
            defaultExpanded=False,
            maxCollapsedHeight=500,
            withCopyButton=True,
            withExpandButton=True,
        ),
    ],
    id="export-stk-code-modal",
    title=[html.I("stk"), " code"],
    size="lg",
    centered=True,
    opened=False,
)


# Kept outside the modal, which unmounts its contents when closed
export_stk_code_download = dcc.Download(id="export-stk-code-download")


# Opened by the rail's image button. Image options are set each
# time it opens (callbacks/shell/export_images.py)
export_images_modal = dmc.Modal(
    [
        dmc.CheckboxGroup(
            part_cards(
                [
                    part_card(
                        dmc.Checkbox(
                            id=f"export-images-{value}-checkbox",
                            value=value,
                            label=label,
                        )
                    )
                    for value, label in EXPORT_IMAGES.items()
                ]
            ),
            id="export-images-checkboxes",
            value=[],
            **{"aria-label": "Images"},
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
        part_cards(
            [
                part_card(
                    dmc.Checkbox(id="export-molecules-mol-checkbox", label="Molecule")
                ),
                bbs_card("export-molecules"),
            ]
        ),
        dmc.Group(
            [
                dmc.Select(
                    id="export-molecules-type-select",
                    data=[
                        {"value": extension, "label": f".{extension}"}
                        for extension in MOL_WRITERS
                    ],
                    value=next(iter(MOL_WRITERS)),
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
