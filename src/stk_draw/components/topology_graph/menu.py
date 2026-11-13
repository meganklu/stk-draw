from dash import dcc, html
import dash_mantine_components as dmc

from components.common.menus import (
    dropdown_target,
    radius_menu_items,
    submenu_target,
)
from components.common.tooltip import with_tooltip
from components.topology_graph.modals import (
    graph_stk_code_modal,
    graph_stk_graph_modal,
    graph_vertex_colors_modal,
)


def graph_upload_item(index, label="Open topology graph from file"):
    """Menu item that opens a topology graph from a .json file.

    All instances share one callback via the pattern-matching id
    ``{"type": "graph-upload", "index": index}``, so ``index`` must be
    unique per instance. The containing ``dmc.Menu`` needs
    ``keepMounted=True`` so the upload stays mounted while its file dialog
    is open.
    """
    return dcc.Upload(
        id={"type": "graph-upload", "index": index},
        children=dmc.MenuItem(label, n_clicks=0),
        accept=".json",
    )


graph_open_dropdown = dmc.Menu(
    [
        dropdown_target("Open", "graph-open-dropdown-button"),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Open new graph", id="graph-new-button", n_clicks=0),
                graph_upload_item("graph-menu", "Open from file"),
                dmc.MenuItem("Open from stk", id="graph-stk-graph-modal-button", n_clicks=0),
            ]
        ),
    ],
    id="graph-open-dropdown",
    # dcc.Upload must stay mounted while its file dialog is open
    keepMounted=True,
    position="bottom-start",
)


graph_export_dropdown = dmc.Menu(
    [
        dropdown_target("Export", "graph-export-dropdown-button"),
        dmc.MenuDropdown(
            [
                dmc.MenuLabel("Topology graph"),
                dmc.MenuItem("Save to file (.json)", id="graph-save-button", n_clicks=0),
                dmc.MenuItem("stk code (.py)", id="graph-stk-code-modal-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.MenuLabel("Graphics"),
                dmc.MenuItem("Topology graph (.png)", id="graph-export-png-button", n_clicks=0),
            ]
        ),
    ],
    id="graph-export-dropdown",
    # Keeps the items mounted for the callbacks that disable them
    keepMounted=True,
    position="bottom-start",
)


graph_selection_dropdown = dmc.Menu(
    [
        dropdown_target("Selection", "graph-selection-dropdown-button"),
        dmc.MenuDropdown(
            [
                dmc.MenuItem(
                    "Select all",
                    id="graph-select-all-button",
                    n_clicks=0,
                    rightSection=dmc.Kbd("⌘ + A"),
                ),
                dmc.MenuDivider(),
                dmc.MenuItem(
                    "Enable select multiple",
                    id="graph-enable-select-multiple-button",
                    n_clicks=0,
                    disabled=False,
                    rightSection=dmc.Kbd("shift"),
                ),
                dmc.MenuItem(
                    "Disable select multiple",
                    id="graph-disable-select-multiple-button",
                    n_clicks=0,
                    disabled=True,
                ),
                dmc.MenuDivider(),
                dmc.MenuItem(
                    "Deselect",
                    id="graph-deselect-button",
                    n_clicks=0,
                    disabled=True,
                ),
            ],
        ),
    ],
    id="graph-selection-dropdown",
    keepMounted=True,
    position="bottom-start",
)


graph_view_dropdown = dmc.Menu(
    [
        dropdown_target("View", "graph-view-dropdown-button"),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Reset camera", id="graph-reset-camera-button", n_clicks=0),
                dmc.MenuDivider(),
                dmc.SubMenu(
                    [
                        submenu_target("Appearance"),
                        dmc.SubMenuDropdown(
                            [
                                *radius_menu_items("graph"),
                                dmc.MenuDivider(),
                                dmc.MenuLabel("Colors"),
                                dmc.MenuItem(
                                    "Set vertex type colors",
                                    id="graph-vertex-colors-modal-button",
                                    n_clicks=0,
                                ),
                            ]
                        ),
                    ],
                    id="graph-appearance-dropdown",
                ),
            ]
        ),
    ],
    id="graph-view-dropdown",
    # Keeps the items mounted for the callbacks that disable them
    keepMounted=True,
    position="bottom-start",
)


# Kept outside the menus, which can unmount their contents when closed
graph_downloads = html.Div(
    [
        dcc.Download(id="graph-file-download"),
        dcc.Download(id="graph-stk-code-download"),
        dcc.Download(id="graph-png-download"),
    ]
)


graph_interaction_mode_control = dmc.SegmentedControl(
    id="graph-interaction-mode-control",
    data=[
        {"label": "Navigate", "value": "1"},
        {"label": "Manipulate", "value": "2"},
    ],
    value="1",
    fullWidth=True,
    color="blue",
)


graph_vertex_type_select = dmc.Select(
    id="graph-vertex-type-select",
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
                        graph_selection_dropdown,
                        graph_view_dropdown,
                    ],
                    gap=0
                ),
            ],
            gap="sm",
            mb="xs",
        ),
        dmc.Group(
            children=[
                graph_interaction_mode_control,
                graph_vertex_type_select,
                with_tooltip(
                    dmc.Button(
                        "Add vertex",
                        id="graph-add-vertex-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="graph-add-vertex-tooltip",
                    label="Select vertex type",
                ),
                with_tooltip(
                    dmc.Button(
                        "Delete",
                        id="graph-delete-button",
                        n_clicks=0,
                        disabled=True,
                    ),
                    id="graph-delete-tooltip",
                    label="Select vertices or edges to delete",
                ),
                dmc.Popover(
                    [
                        dmc.PopoverTarget(
                            dmc.Button(
                                "Clean up",
                                id="graph-clean-up-button",
                                n_clicks=0,
                            ),
                        ),
                        dmc.PopoverDropdown(
                            dmc.NumberInput(
                                label="Scale",
                                placeholder="Enter scale",
                                id="graph-clean-up-scale-input",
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
                    id="graph-clean-up-popover",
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
        graph_stk_graph_modal,
        graph_stk_code_modal,
        graph_vertex_colors_modal,
    ]

)
