import dash_bootstrap_components as dbc

from views.functional_groups import functional_group_view

select_fg_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("Select atoms", id="select-fg-atoms-button"),
        dbc.DropdownMenuItem("Select bonders", id="select-fg-bonders-button"),
        dbc.DropdownMenuItem("Select deleters", id="select-fg-deleters-button"),
        dbc.DropdownMenuItem("Select placers", id="select-fg-placers-button"),
        dbc.DropdownMenuItem(divider=True),
        dbc.DropdownMenuItem("Deselect", id="deselect-fg-atoms-button"),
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
                                    functional_group_view
                                ],
                                style={"minHeight": 0},
                            ),
                            id="functional-group-card",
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
