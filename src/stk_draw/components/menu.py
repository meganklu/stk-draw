from dash import dcc, html
import dash_bootstrap_components as dbc

from stk_utils.topology_types import topology_type_options
from components.file_dropdown import file_dropdown
from components.view_dropdown import view_dropdown
from components.building_blocks import building_blocks_modal, edit_bb_modal
from components.functional_groups import edit_fg_modal

interaction_mode_radios = dbc.RadioItems(
    id="interaction-mode-radios",
    class_name="btn-group",
    input_class_name="btn-check",
    label_class_name="btn btn-outline-primary",
    label_checked_class_name="active",
    options=[
        {"label": "Navigate", "value": 1},
        {"label": "Manipulate", "value": 2},
    ],
    value=1,
)

selection_buttons = dbc.ButtonGroup(
    [
        dbc.Button("Enable select multiple", id="select-multiple", n_clicks=0),
        dbc.Button("Deselect", id="deselect-button", n_clicks=0, value=True),
    ],
    id="selection-buttons",
)

optimize_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("Collapser", id="collapser-button"),
        dbc.DropdownMenuItem("MCHammer", id="mchammer-button"),
        dbc.DropdownMenuItem("GFN-FF", id="gfnff-button"),
    ],
    id="optimize-dropdown",
    label="Optimize",
)


type_select = dcc.Dropdown(
    id="type-select",
    options=topology_type_options(),
    placeholder="Select topology graph type",
    multi=False,
    clearable=False,
    searchable=True,
    closeOnSelect=True,
)


vertex_type_select = dcc.Dropdown(
    id="vertex-type-select",
    options=[],
    value=None,
    placeholder="Select vertex type",
    multi=False,
    clearable=True,
    searchable=True,
    closeOnSelect=True,
)

menu_bar = dbc.Nav(
    [
        file_dropdown,
        view_dropdown,
    ]
)

view_menu = dbc.Row(
    children=[
        dbc.Col(
            menu_bar,
            width="auto",
        ),
        dbc.Col(
            selection_buttons,
            width="auto",
        ),
        dbc.Col(
            dbc.Switch(
                id="sync-views-switch",
                label="Sync views",
                value=False,
            ),
            width="auto",
        ),
    ],
    align="center",
    justify="start",
    class_name="mb-2",
)

graph_menu = dbc.Row(
    children=[
        dbc.Col(
            "Topology graph",
            class_name="menu-label",
            width="auto",
        ),
        dbc.Col(
            interaction_mode_radios,
            class_name="radio-group",
            width="auto",
        ),
        dbc.Col(
            type_select,
            width="auto",
        ),
        dbc.Col(
            vertex_type_select,
            width="auto",
        ),
        dbc.Col(
            dbc.Button(
                "Add vertex",
                id="add-vertex-button",
                n_clicks=0,
                disabled=True,
            ),
            id="add-vertex-button-wrapper",
            width="auto",
        ),
        dbc.Tooltip(
            "Select vertex type",
            id="add-vertex-tooltip",
            target="add-vertex-button-wrapper",
        ),
        dbc.Col(
            dbc.Button(
                "Delete",
                id="delete-button",
                n_clicks=0,
                disabled=True,
            ),
            id="delete-button-wrapper",
            width="auto",
        ),
        dbc.Tooltip(
            "Select vertices or edges to delete",
            id="delete-tooltip",
            target="delete-button-wrapper",
        ),
    ],
    align="center",
    justify="center",
    class_name="menu-row gy-2",
)


bb_menu = html.Div(
    [
        dbc.Row(
            children=[
                dbc.Col(
                    "Building blocks",
                    class_name="menu-label",
                    width="auto",
                ),
                dbc.Col(
                    dcc.Dropdown(
                        id="menu-bb-select",
                        options=[],
                        value=None,
                        placeholder="Select building block",
                        multi=False,
                        clearable=True,
                        searchable=False,
                        closeOnSelect=True,
                    ),
                    width="auto",
                ),
            ],
            align="center",
            justify="center",
            class_name="menu-row gy-2 mb-2",
        ),
        dbc.Row(
            children=[
                dbc.Col(
                    dbc.Button(
                        "Edit building blocks",
                        id="edit-bbs-button",
                        n_clicks=0,
                    ),
                    width="auto",
                ),
                dbc.Col(
                    dbc.Button(
                        "Add new building block",
                        id="menu-add-bb-button",
                        n_clicks=0,
                    ),
                    width="auto",
                ),
            ],
            align="center",
            justify="center",
            class_name="menu-row gy-2",
        ),
        building_blocks_modal,
        edit_bb_modal,
        edit_fg_modal,
    ]
)

mol_menu = dbc.Row(
    children=[
        dbc.Col(
            "Molecule",
            class_name="menu-label",
            width="auto",
        ),
        dbc.Col(
            optimize_dropdown,
            id="optimize-dropdown-wrapper",
            width="auto",
        ),
        dbc.Tooltip(
            "Build molecule to optimize",
            id="optimize-tooltip",
            target="optimize-dropdown-wrapper",
        ),
    ],
    align="center",
    justify="start",
    class_name="menu-row gy-2",
)
