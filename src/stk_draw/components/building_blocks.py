import dash_bootstrap_components as dbc
import dash_bio as dashbio
from dash_extensions import EventListener

from views.building_blocks import building_block_view, fg_building_block_view


building_blocks_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Building blocks")),
        # Updated with the current building blocks each time it opens
        dbc.ModalBody(
            id="building-blocks-modal-body",
            children=[
                dbc.Row(
                    children=[
                        dbc.Col(
                            dbc.Select(
                                id="bb-select",
                                options=[],
                                placeholder="Select building block",
                            ),
                            width="auto",
                            style={"flex": "5 0 30vw"},
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Add new building block",
                                id="add-bb-button",
                                n_clicks=0,
                            ),
                            width="auto",
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Delete building block",
                                id="delete-bb-button",
                                n_clicks=0,
                            ),
                            id="delete-bb-button-wrapper",
                            width="auto",
                        ),
                        dbc.Tooltip(
                            "Select building block to delete",
                            id="delete-bb-tooltip",
                            target="delete-bb-button-wrapper",
                        ),
                    ],
                    align="center",
                    justify="center",
                    class_name="menu-row mb-2 gy-2",
                ),
                dbc.Row(
                    children=[
                        dbc.Col(
                            dbc.Button(
                                "Edit building block",
                                id="edit-bb-button",
                                n_clicks=0,
                            ),
                            id="edit-bb-button-wrapper",
                            width="auto",
                        ),
                        dbc.Tooltip(
                            "Select building block to edit",
                            id="edit-bb-tooltip",
                            target="edit-bb-button-wrapper",
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Edit functional groups",
                                id="edit-fgs-button",
                                n_clicks=0,
                            ),
                            id="edit-fgs-button-wrapper",
                            width="auto",
                        ),
                        dbc.Tooltip(
                            "Select building block to edit functional groups",
                            id="edit-fgs-tooltip",
                            target="edit-fgs-button-wrapper",
                        ),
                        dbc.Col(
                            dbc.Button(
                                "New conformer",
                                id="new-conformer-button",
                                n_clicks=0,
                            ),
                            id="new-conformer-button-wrapper",
                            width="auto",
                        ),
                        dbc.Tooltip(
                            "Select building block to generate new conformer",
                            id="new-conformer-tooltip",
                            target="new-conformer-button-wrapper",
                        ),
                    ],
                    align="end",
                    justify="center",
                    class_name="menu-row mb-2 gy-2",
                ),
                dbc.Row(
                    style={"height": "60vh"},
                    justify="center",
                    children=dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    building_block_view
                                ],
                                style={"minHeight": 0},
                            ),
                            id="building-block-card",
                            outline=True,
                            class_name="h-100",
                        ),
                    ),
                ),
            ]
        ),
        dbc.ModalFooter(
            [
                dbc.Button(
                    "Reset",
                    id="reset-building-blocks-button",
                    outline=True,
                    n_clicks=0,
                ),
                dbc.Button(
                    "Save",
                    id="save-building-blocks-button",
                    class_name="ms-auto",
                    n_clicks=0,
                ),
            ]
        ),
    ],
    id="building-blocks-modal",
    size="xl",
    centered=True,
    is_open=False,
)


edit_bb_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Edit building block")),
        dbc.ModalBody(
            id="edit-bb-modal-body",
            children=[
                dbc.Row(
                    children=[
                        dbc.Col(
                            children=EventListener(
                                id="bb-name-input-listener",
                                events=[{"event": "dblclick", "props": ["target.value", "target.id"]}],
                                children=dbc.Input(
                                    id="bb-name-input",
                                    placeholder="bb",
                                    value="",
                                    type="text",
                                    readonly=True,
                                    n_submit=0,
                                    n_blur=0,
                                ),
                            ),
                            sm=12,
                            lg=9,
                        ),
                        dbc.Col(
                            children=[
                                dbc.Button(
                                    "Edit name",
                                    id="bb-name-button",
                                    type="submit",
                                    class_name="w-100 text-nowrap",
                                ),
                                dbc.Button(
                                    "Save name",
                                    id="bb-name-save-button",
                                    type="submit",
                                    class_name="w-100 text-nowrap",
                                    style={"display": "none"},
                                ),
                            ],
                            sm=12,
                            lg=3,
                        ),
                    ],
                    align="end",
                    justify="center",
                    class_name="mb-2 gy-2",
                ),
                dbc.Row(
                    children=[
                        dbc.Col(
                            children=EventListener(
                                id="bb-smiles-input-listener",
                                events=[{"event": "dblclick", "props": ["target.value", "target.id"]}],
                                children=dbc.Input(
                                    id="bb-smiles-input",
                                    placeholder="SMILES",
                                    value="",
                                    type="text",
                                    readonly=True,
                                    n_submit=0,
                                    n_blur=0,
                                ),
                            ),
                            sm=12,
                            lg=9,
                        ),
                        dbc.Col(
                            children=[
                                dbc.Button(
                                    "Edit SMILES",
                                    id="bb-smiles-button",
                                    type="submit",
                                    class_name="w-100 text-nowrap",
                                ),
                                dbc.Button(
                                    "Save SMILES",
                                    id="bb-smiles-save-button",
                                    type="submit",
                                    class_name="w-100 text-nowrap",
                                    style={"display": "none"},
                                ),
                            ],
                            sm=12,
                            lg=3,
                        ),
                    ],
                    align="end",
                    justify="center",
                    class_name="mb-2 gy-2",
                ),
                dbc.Row(
                    justify="center",
                    children=dbc.Col(
                        dashbio.Jsme(
                            id="jsme-editor",
                            width="100%",
                            height="60vh",
                            smiles="",
                            eventSmiles="",
                        ),
                    ),
                ),
            ]
        ),
        dbc.ModalFooter(
            [
                dbc.Button(
                    "Reset",
                    id="reset-edit-bb-button",
                    outline=True,
                    n_clicks=0,
                ),
                dbc.Button(
                    "Save",
                    id="save-edit-bb-button",
                    class_name="ms-auto",
                    n_clicks=0,
                ),
            ]
        ),
    ],
    id="edit-bb-modal",
    size="xl",
    centered=True,
    is_open=False,
)


select_fg_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("Select atoms", id="select-fg-atoms-button"),
        dbc.DropdownMenuItem("Select bonders", id="select-fg-bonders-button"),
        dbc.DropdownMenuItem("Select deleters", id="select-fg-deleters-button"),
        dbc.DropdownMenuItem("Select placers", id="select-fg-placers-button"),
    ],
    id="select-fg-dropdown",
    label="Select functional group atoms",
)


edit_fg_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Edit functional groups")),
        dbc.ModalBody(
            id="edit-fg-modal-body",
            children=[
                dbc.Row(
                    children=[
                        dbc.Col(
                            dbc.Select(
                                id="fg-select",
                                options=[],
                                placeholder="Select functional group",
                            ),
                            width="auto",
                            style={"flex": "5 0 30vw"},
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Add new functional group",
                                id="add-fg-button",
                                n_clicks=0,
                            ),
                            width="auto",
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Delete functional group",
                                id="delete-fg-button",
                                n_clicks=0,
                            ),
                            id="delete-fg-button-wrapper",
                            width="auto",
                        ),
                        dbc.Tooltip(
                            "Select functional group to delete",
                            id="delete-fg-tooltip",
                            target="delete-fg-button-wrapper",
                        ),
                    ],
                    align="center",
                    justify="center",
                    class_name="menu-row mb-2 gy-2",
                ),
                dbc.Row(
                    children=[

                        dbc.Col(
                            select_fg_dropdown,
                            id="select-fg-dropdown-wrapper",
                            width="auto",
                        ),
                        dbc.Tooltip(
                            "Select functional group to select atoms",
                            id="select-fg-tooltip",
                            target="select-fg-dropdown-wrapper",
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Edit functional group",
                                id="edit-fg-button",
                                n_clicks=0,
                            ),
                            id="edit-fg-button-wrapper",
                            width="auto",
                        ),
                        dbc.Tooltip(
                            "Select a functional group to edit",
                            id="edit-fg-tooltip",
                            target="edit-fg-button-wrapper",
                        ),
                    ],
                    align="center",
                    justify="center",
                    class_name="menu-row mb-2 gy-2",
                ),
                dbc.Row(
                    style={"height": "60vh"},
                    justify="center",
                    children=dbc.Col(
                        dbc.Card(
                            dbc.CardBody(
                                [
                                    fg_building_block_view
                                ],
                                style={"minHeight": 0},
                            ),
                            id="fg-building-block-card",
                            outline=True,
                            class_name="h-100",
                        ),
                    ),
                ),
            ]
        ),
        dbc.ModalFooter(
            [
                dbc.Button(
                    "Reset",
                    id="reset-edit-fg-button",
                    outline=True,
                    n_clicks=0,
                ),
                dbc.Button(
                    "Save",
                    id="save-edit-fg-button",
                    class_name="ms-auto",
                    n_clicks=0,
                ),
            ]
        ),
    ],
    id="edit-fg-modal",
    size="xl",
    centered=True,
    is_open=False,
)
# TODO: make edit-fg-modal layout consistent with building-blocks-modal
