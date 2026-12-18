from dash import dcc, html
import dash_mantine_components as dmc

from components.common.cards import part_card, part_cards
from components.common.notification import alert
from components.common.tooltip import with_tooltip
from components.stk_molecule.menu import MOL_EXPORT_FORMATS
from workspace.merge import (
    ADD,
    KEEP_BOTH,
    REPLACE_EXISTING,
    REPLACE_LIBRARY,
    SKIP,
)


# Images that can be exported: checkbox value -> label. Each value is its
# view's id prefix ("<value>-view"), which assets/export.js captures
EXPORT_IMAGES = {
    "graph": "Topology graph",
    "mol": "Molecule",
}


def bbs_card(prefix: str, **kwargs):
    """Card with a checkbox for every building block ("<prefix>-bbs-checkbox",
    checked when every building block is and indeterminate when only some
    are) and one for each ("<prefix>-bbs", filled into
    "<prefix>-bb-checkboxes")."""
    return part_card(
        dmc.Checkbox(id=f"{prefix}-bbs-checkbox", label="Building blocks"),
        dmc.CheckboxGroup(
            dmc.Stack(id=f"{prefix}-bb-checkboxes", gap="sm"),
            id=f"{prefix}-bbs",
            value=[],
            pl="xl",
            **{"aria-label": "Building blocks"},
        ),
        **kwargs,
    )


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
        part_cards(
            [
                part_card(dmc.Checkbox(id="save-graph-checkbox", label="Topology graph")),
                bbs_card("save"),
                part_card(dmc.Checkbox(id="save-mol-checkbox", label="Molecule")),
            ]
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


# Opened by opening a workspace file (the rail's open
# button, ⌘O, or dropping a file on the workspace). It offers the file's parts,
# which are set each time it opens (callbacks/shell/open.py)
open_modal = dmc.Modal(
    [
        part_cards(
            [
                part_card(
                    dmc.Checkbox(id="open-graph-checkbox", label="Topology graph"),
                    id="open-graph-card",
                ),
                part_card(
                    dmc.Checkbox(id="open-bbs-checkbox", label="Building blocks"),
                    [
                        dmc.CheckboxGroup(
                            # Filled with a checkbox per building block
                            dmc.Stack(id="open-bb-checkboxes", gap="sm"),
                            id="open-bbs",
                            value=[],
                            pl="xl",
                            **{"aria-label": "Building blocks"},
                        ),
                        # Shown while some selected building blocks have the
                        # same names as ones in the library
                        html.Div(
                            alert(
                                [
                                    # Names them
                                    html.Div(id="open-conflict-message"),
                                    dmc.SegmentedControl(
                                        id="open-conflict-control",
                                        data=[
                                            {"label": "Replace existing", "value": REPLACE_EXISTING},
                                            {"label": "Keep both", "value": KEEP_BOTH},
                                            {"label": "Skip", "value": SKIP},
                                        ],
                                        value=REPLACE_EXISTING,
                                        fullWidth=True,
                                        size="xs",
                                        mt="sm",
                                        color="var(--mantine-primary-color-filled)",
                                        **{"aria-label": "Building blocks with the same name"},
                                    ),
                                ],
                                "warning",
                            ),
                            id="open-conflict-section",
                            className="alert-with-control",
                        ),
                    ],
                    right=html.Div(
                        dmc.SegmentedControl(
                            id="open-bbs-mode-control",
                            data=[
                                {"label": "Add to library", "value": ADD},
                                {"label": "Replace library", "value": REPLACE_LIBRARY},
                            ],
                            value=ADD,
                            size="xs",
                            styles={"label": {"whiteSpace": "nowrap"}},
                            color="var(--mantine-primary-color-filled)",
                            **{"aria-label": "Add building blocks to library or replace it"},
                        ),
                        id="open-bbs-mode-section",
                    ),
                    id="open-bbs-section",
                ),
                part_card(
                    dmc.Checkbox(id="open-mol-checkbox", label="Molecule"),
                    id="open-mol-card",
                ),
                # Warns about vertices that will lose their building block
                html.Div(id="open-assignment-alert"),
            ]
        ),
        dmc.Group(
            [
                # Disabled while nothing is selected
                with_tooltip(
                    dmc.Button(
                        "Open",
                        id="open-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="open-tooltip",
                    label="Select what to open",
                ),
            ],
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="open-modal",
    title="Open",
    size="md",
    opened=False,
    centered=True,
)


open_stores = html.Div(
    [
        # The opened file while its modal is open: {"filename", "workspace"}
        dcc.Store(id="open-file", data=None),
        # An opened molecule waiting for its graph to be rebuilt, which it
        # replaces (callbacks/stk_molecule/construction.py):
        # {"graph": graph data, "mol": mol data}
        dcc.Store(id="open-molecule", data=None),
    ]
)
