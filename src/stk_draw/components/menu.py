import dash_bootstrap_components as dbc

from stk_utils.topology_types import topology_type_options, vertex_types
from components.file_dropdown import file_dropdown
from components.view_dropdown import view_dropdown
from components.building_blocks import building_blocks_modal

interaction_mode_radios = dbc.RadioItems(
    id="interaction-mode-radios",
    className="btn-group",
    inputClassName="btn-check",
    labelClassName="btn btn-outline-primary",
    labelCheckedClassName="active",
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


def type_select(initial_graph):
    return dbc.Select(
        id="type-select",
        options=topology_type_options(),
        value=initial_graph.type,
    )


def vertex_type_select(initial_graph):
    return dbc.Select(
        id="vertex-type-select", options=vertex_types(initial_graph.type)
    )

menu_bar = dbc.Nav(
    [
        file_dropdown,
        view_dropdown,
    ]
)

view_menu_row = dbc.Row(
    children=[
        dbc.Col(
            menu_bar,
            width="auto",
        ),
        dbc.Col(
            interaction_mode_radios,
            class_name="radio-group",
            width="auto",
        ),
        dbc.Col(
            selection_buttons,
            width="auto",
        ),
    ],
    align="center",
    justify="start",
    class_name="mb-2",
)

def graph_menu_row(initial_graph):
    return dbc.Row(
        children=[
            dbc.Col(
                "Topology graph",
                width="auto",
            ),
            dbc.Col(
                type_select(initial_graph),
                width="auto",
            ),
            dbc.Col(
                vertex_type_select(initial_graph),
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
                "Select a vertex type",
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
        justify="start",
        class_name="mb-2",
    )


bb_menu_row = dbc.Row(
    children=[
        dbc.Col(
            "Building blocks",
            width="auto",
        ),
        dbc.Col(
            dbc.Select(
                id="menu-bb-select",
                options=[],
            ),
            width="auto",
        ),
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
        building_blocks_modal,
    ],
    align="center",
    justify="start",
    class_name="mb-2",
)

mol_menu_row = dbc.Row(
    children=[
        dbc.Col(
            "Molecule",
            width="auto",
        ),
        dbc.Col(
            optimize_dropdown,
            width="auto",
        ),
    ],
    align="center",
    justify="start",
    class_name="mb-2",
)
