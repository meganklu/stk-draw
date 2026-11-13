from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from components.common.tooltip import with_tooltip
from components.topology_graph.modals import stk_graphs_modal, stk_code_modal


def open_graph_file_item(index, label="Open topology graph from file"):
    """Menu item that opens a topology graph from a .json file.

    All instances share one callback via the pattern-matching id
    ``{"type": "upload-graph-file", "index": index}``, so ``index`` must be
    unique per instance. The containing ``dmc.Menu`` needs
    ``keepMounted=True`` so the upload stays mounted while its file dialog
    is open.
    """
    return dcc.Upload(
        id={"type": "upload-graph-file", "index": index},
        children=dmc.MenuItem(label, n_clicks=0),
        accept=".json",
    )


graph_open_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Open",
                id="open-graph-dropdown-button",
                variant="subtle",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Open new graph", id="open-new-button", n_clicks=0),
                open_graph_file_item("graph-menu", "Open from file"),
                dmc.MenuItem("Open from stk", id="open-from-stk-button", n_clicks=0),
            ]
        ),
    ],
    id="open-graph-dropdown",
    # dcc.Upload must stay mounted while its file dialog is open
    keepMounted=True,
    position="bottom-start",
)


graph_export_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Export",
                variant="subtle",
                id="export-graph-dropdown-button",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Export stk code", id="stk-code-button", n_clicks=0,),
            ]
        ),
    ],
    id="export-graph-dropdown",
    keepMounted=True,
    position="bottom-start",
)


selection_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Selection",
                variant="subtle",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            )
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem(
                    "Select all",
                    id="select-all-button",
                    n_clicks=0,
                    rightSection=dmc.Kbd("⌘ + A"),
                ),
                dmc.MenuDivider(),
                dmc.MenuItem(
                    "Enable select multiple",
                    id="enable-select-multiple-button",
                    n_clicks=0,
                    disabled=False,
                    rightSection=dmc.Kbd("shift"),
                ),
                dmc.MenuItem(
                    "Disable select multiple",
                    id="disable-select-multiple-button",
                    n_clicks=0,
                    disabled=True,
                ),
                dmc.MenuDivider(),
                dmc.MenuItem(
                    "Deselect",
                    id="deselect-button",
                    n_clicks=0,
                    disabled=True,
                ),
            ],
        ),
    ],
    keepMounted=True,
)


graph_downloads = html.Div(
    [
        dcc.Download(id="download-stk-code"),
    ]
)


interaction_mode_control = dmc.SegmentedControl(
    id="interaction-mode-control",
    data=[
        {"label": "Navigate", "value": "1"},
        {"label": "Manipulate", "value": "2"},
    ],
    value="1",
    fullWidth=True,
    color="blue",
)


vertex_type_select = dmc.Select(
    id="vertex-type-select",
    className="menu-select",
    data=[],
    value=None,
    placeholder="Select vertex type",
    clearable=True,
    searchable=True,
)


graph_menu = html.Div(
    [
        dmc.Group(
            children=[
                html.Div("Topology graph", className="menu-label"),
                dmc.Group(
                    [
                        graph_open_dropdown,
                        graph_export_dropdown,
                        selection_dropdown
                    ],
                    gap=0
                ),
            ],
            gap="sm",
            mb="xs",
        ),
        dmc.Group(
            children=[
                interaction_mode_control,
                vertex_type_select,
                with_tooltip(
                    dmc.Button(
                        "Add vertex",
                        id="add-vertex-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="add-vertex-tooltip",
                    label="Select vertex type",
                ),
                with_tooltip(
                    dmc.Button(
                        "Delete",
                        id="delete-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="delete-tooltip",
                    label="Select vertices or edges to delete",
                ),
                dmc.Popover(
                    [
                        dmc.PopoverTarget(
                            dmc.Button(
                                "Clean up",
                                id="clean-up-layout-button",
                                n_clicks=0,
                            ),
                        ),
                        dmc.PopoverDropdown(
                            dmc.NumberInput(
                                label="Scale",
                                placeholder="Enter scale",
                                id="clean-up-scale-input",
                                value=1,
                                min=0,
                                startValue=1,
                                step=0.1,
                                allowNegative=False,
                                allowDecimal=True,
                                decimalScale=2,
                                fixedDecimalScale=True,
                            )
                        ),
                    ],
                    id="clean-up-popover",
                    width=200,
                    position="top",
                    withArrow=True,
                ),
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
        graph_downloads,
        stk_graphs_modal,
        stk_code_modal,
    ]

)
