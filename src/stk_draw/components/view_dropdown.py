import dash_bootstrap_components as dbc

from utils.colors import rgb_to_hexadecimal


def vertex_color_selector(graph):
    children = []
    for vertex_type, color in graph.vertex_type_colors.items():
        children.append(
            dbc.Col(
                [
                    dbc.Label(vertex_type),
                    dbc.Input(
                        type="color",
                        id=f"{vertex_type}-color",
                        value=rgb_to_hexadecimal(color),
                        style={"width": 75, "height": 50},
                    ),
                ],
                class_name="d-flex flex-column align-items-center",
            )
        )
    return dbc.Row(children, class_name="row-cols-1 row-cols-md-2 g-3")


vertex_colors_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Vertex type colors")),
        # Filled with the current graph's colors each time it opens
        dbc.ModalBody(id="vertex-colors-modal-body", children=[]),
        dbc.ModalFooter(
            [
                dbc.Button(
                    "Reset",
                    id="reset-vertex-colors-button",
                    outline=True,
                    n_clicks=0,
                ),
                dbc.Button(
                    "Save",
                    id="save-vertex-colors-button",
                    class_name="ms-auto",
                    n_clicks=0,
                ),
            ]
        ),
    ],
    id="vertex-colors-modal",
    is_open=False,
    scrollable=True,
)

appearance_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem(
            "Increase tube radius", id="increase-tube-radius-button"
        ),
        dbc.DropdownMenuItem(
            "Decrease tube radius",
            id="decrease-tube-radius-button",
            disabled=False,
        ),
        dbc.DropdownMenuItem(
            "Reset tube radius", id="reset-tube-radius-button"
        ),
        dbc.DropdownMenuItem(divider=True),
        dbc.DropdownMenuItem(
            "Increase sphere radius", id="increase-sphere-radius-button"
        ),
        dbc.DropdownMenuItem(
            "Decrease sphere radius",
            id="decrease-sphere-radius-button",
            disabled=False,
        ),
        dbc.DropdownMenuItem(
            "Reset sphere radius", id="reset-sphere-radius-button"
        ),
        dbc.DropdownMenuItem(divider=True),
        dbc.DropdownMenuItem(
            "Edit vertex type colors",
            id="vertex-colors-modal-button",
            n_clicks=0,
        ),
        vertex_colors_modal,
    ],
    id="appearance-dropdown",
    direction="end",
    label="Appearance",
    class_name="internal-dropdown",
)

view_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem(
            "Reset topology graph camera",
            id="reset-graph-camera-button",
            n_clicks=0,
        ),
        dbc.DropdownMenuItem(
            "Reset stk molecule camera",
            id="reset-mol-camera-button",
            n_clicks=0,
        ),
        dbc.DropdownMenuItem(
            "Reset cameras", id="reset-cameras-button", n_clicks=0
        ),
        dbc.DropdownMenuItem(divider=True),
        appearance_dropdown,
    ],
    id="view-dropdown",
    label="View",
    nav=True,
)
