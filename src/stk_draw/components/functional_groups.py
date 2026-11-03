from dash import html, dcc
import dash_bootstrap_components as dbc
from dash_extensions import EventListener

from views.functional_groups import functional_group_view
from stk_utils.functional_group_factories import fg_factory_options


add_fg_factory_menu = dbc.Col(
    children=[
        dbc.Row(
            dbc.Col(
                dcc.Dropdown(
                    id="fg-factory-select",
                    options=fg_factory_options(),
                    value=None,
                    placeholder="Select functional group factory",
                    multi=False,
                    clearable=True,
                    searchable=True,
                    closeOnSelect=True,
                ),
            ),
            class_name="mb-2"
        ),
        dbc.Row(
            children=[
                dbc.Col(
                    children=[
                        EventListener(
                            id="fg-string-input-listener",
                            events=[{"event": "dblclick", "props": ["target.value", "target.id"]}],
                            children=dbc.Input(
                                id="fg-string-input",
                                placeholder="SMARTS string",
                                value="",
                                type="text",
                                readonly=True,
                                n_submit=0,
                                n_blur=0,
                            ),
                        ),
                    ],
                    width="auto",
                    style={"flex": "5 0 10vw"},
                ),
                dbc.Col(
                    children=[
                        dbc.Button(
                            "Edit SMARTS string",
                            id="fg-string-button",
                            type="submit",
                            class_name="w-100 text-nowrap",
                        ),
                        dbc.Button(
                            "Save SMARTS string",
                            id="fg-string-save-button",
                            type="submit",
                            class_name="w-100 text-nowrap",
                            style={"display": "none"},
                        ),
                    ],
                    width="auto",
                    id="fg-string-button-col",
                ),
            ],
            id="fg-string-row",
            align="center",
            justify="center",
            class_name="menu-row mb-2 gy-2",
            style={"display": "none"},
        ),
        dbc.Row(
            children=[
                dbc.Col(
                    children=[
                        "Bonders"
                    ],
                    width=2,
                ),
                dbc.Col(
                    children=[
                        dcc.Dropdown(
                            id="bonders-dropdown",
                            options=[],
                            value=[],
                            multi=True,
                            clearable=True,
                            searchable=False,
                            placeholder="Select bonders",
                            closeOnSelect=False,
                            debounce=True,
                        ),
                    ],
                    width=10,
                ),
            ],
            id="fg-bonders-row",
            align="center",
            justify="center",
            class_name="mb-2",
            style={"display": "none"},
        ),
        dbc.Row(
            children=[
                dbc.Col(
                    children=[
                        "Deleters"
                    ],
                    width=2,
                ),
                dbc.Col(
                    children=[
                        dcc.Dropdown(
                            id="deleters-dropdown",
                            options=[],
                            value=[],
                            multi=True,
                            clearable=True,
                            searchable=False,
                            placeholder="Select deleters",
                            closeOnSelect=False,
                            debounce=True,
                        ),
                    ],
                    width=10,
                ),
            ],
            id="fg-deleters-row",
            align="center",
            justify="center",
            class_name="mb-2",
            style={"display": "none"},
        ),
        dbc.Row(
            children=[
                dbc.Col(
                    children=[
                        "Placers"
                    ],
                    width=2,
                ),
                dbc.Col(
                    children=[
                        dcc.Dropdown(
                            id="placers-dropdown",
                            options=[],
                            value=[],
                            multi=True,
                            clearable=True,
                            searchable=False,
                            placeholder="Select placers",
                            closeOnSelect=False,
                            debounce=True,
                        ),
                    ],
                    width=10,
                ),
            ],
            id="fg-placers-row",
            align="center",
            justify="center",
            style={"display": "none"},
        ),
    ],
    md=7,
    xs=12,
)


fg_factory_card = dbc.Card(
    [
        dbc.CardBody(
            dbc.CardImg(
                id="fg-factory-image",
                src="",
                class_name="img-fluid",
            ),
            class_name="d-flex align-items-center justify-content-center",
            style={"minHeight": 0, "aspect-ratio": "1 / 1"},
        )
    ],
    id="fg-factory-image-card",
    outline=True,
)



add_fg_factory_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Add functional group factory")),
        dbc.ModalBody(
            id="add-fg-factory-modal-body",
            children=dbc.Row(
                [
                    add_fg_factory_menu,
                    dbc.Col(
                        fg_factory_card,
                        md=5,
                        xs=12,
                    )
                ],
                align="center",
                justify="center",
                class_name="gy-2",
            ),
        ),
        dbc.ModalFooter(
            [
                html.Div(
                    dbc.Button(
                        "Add",
                        id="add-fg-factory-save-button",
                        class_name="ms-auto",
                        n_clicks=0,
                    ),
                    id="add-fg-factory-save-button-wrapper",
                ),
                dbc.Tooltip(
                    "Input SMARTS string and select bonders to add functional group factory",
                    id="add-fg-factory-save-tooltip",
                    target="add-fg-factory-save-button-wrapper",
                ),
            ]
        ),
    ],
    id="add-fg-factory-modal",
    size="lg",
    centered=True,
    is_open=False,
    scrollable=True,
)


add_fg_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("Add functional group factory", id="add-fg-factory-button"),
        dbc.DropdownMenuItem("Add SMARTS functional group factory", id="add-smarts-fg-factory-button"),
        add_fg_factory_modal,
    ],
    id="add-fg-dropdown",
    label="Add new functional group",
)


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
                            dcc.Dropdown(
                                id="fg-select",
                                options=[],
                                placeholder="Select functional group",
                                multi=False,
                                clearable=True,
                                searchable=False,
                                closeOnSelect=True,
                            ),
                            width="auto",
                            style={"flex": "5 0 30vw"},
                        ),
                        dbc.Col(
                            add_fg_dropdown,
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
    scrollable=True,
)
# TODO: make edit-fg-modal layout consistent with building-blocks-modal
