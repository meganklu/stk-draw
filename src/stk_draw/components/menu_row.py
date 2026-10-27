import dash_bootstrap_components as dbc

from stk_utils.topology_types import topology_type_options, vertex_types
from components.file_dropdown import file_dropdown
from components.view_dropdown import view_dropdown
from components.building_blocks import building_block_dropdown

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


def menu_row(initial_graph):
    return dbc.Row(
        children=[
            dbc.Col(
                file_dropdown,
                width="auto",
            ),
            dbc.Col(
                view_dropdown,
                width="auto",
            ),
            dbc.Col(
                interaction_mode_radios,
                class_name="radio-group",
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
                width="auto",
            ),
            dbc.Col(
                dbc.Button(
                    "Delete",
                    id="delete-button",
                    n_clicks=0,
                    disabled=True,
                ),
                width="auto",
            ),
            dbc.Col(
                selection_buttons,
                width="auto",
            ),
        ],
        align="end",
        justify="start",
        class_name="mb-2",
    )


stk_row = dbc.Row(
    children=[
        dbc.Col(
            building_block_dropdown,
            width="auto",
        ),
        dbc.Col(
            optimize_dropdown,
            width="auto",
        ),
    ],
    align="end",
    justify="start",
    class_name="mb-2",
)
