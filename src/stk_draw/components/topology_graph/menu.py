from dash import dcc, html
import dash_mantine_components as dmc

from components.common.menus import (
    dropdown_target,
    radius_menu_items,
    submenu_target,
)
from components.common.tooltip import with_tooltip
from settings.hotkeys import hotkey_kbd
from components.topology_types.panels import type_panels
from components.topology_graph.modals import (
    graph_stk_code_modal,
    graph_stk_graph_modal,
    graph_vertex_colors_modal,
    graph_bb_colors_modal,
)
from settings.config import COLOR_MODE_VERTEX_TYPE, COLOR_MODE_BB


def graph_upload(index, children, **kwargs):
    """``dcc.Upload`` that opens a topology graph from a .json file.

    All instances share one callback via the pattern-matching id
    ``{"type": "graph-upload", "index": index}``, so ``index`` must be
    unique per instance. ``kwargs`` go to ``dcc.Upload`` (e.g.,
    ``disable_click=True`` for a drag-and-drop area). An upload in a
    ``dmc.Menu`` needs ``keepMounted=True`` on the menu so it stays mounted
    while its file dialog is open.
    """
    return dcc.Upload(
        id={"type": "graph-upload", "index": index},
        children=children,
        accept=".json",
        **kwargs,
    )


graph_file_dropdown = dmc.Menu(
    [
        dropdown_target("File", "graph-file-dropdown-button"),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("New graph", id="graph-new-button", n_clicks=0,),
                dmc.MenuDivider(),
                graph_upload(
                    "graph-menu",
                    dmc.MenuItem("Open from file (.json)", id="graph-open-button", n_clicks=0, rightSection=hotkey_kbd("graph-open"),),
                ),
                dmc.MenuItem("Open from stk", id="graph-stk-graph-modal-button", n_clicks=0, rightSection=hotkey_kbd("graph-stk-graph-modal"),),
                dmc.MenuDivider(),
                dmc.MenuItem("Save to file (.json)", id="graph-save-button", n_clicks=0, rightSection=hotkey_kbd("graph-save"),),
                dmc.MenuDivider(),
                dmc.MenuLabel("Export"),
                dmc.MenuItem("stk code (.py)", id="graph-stk-code-modal-button", n_clicks=0),
                dmc.MenuItem("Image (.png)", id="graph-export-png-button", n_clicks=0),
            ]
        ),
    ],
    id="graph-file-dropdown",
    # dcc.Upload must stay mounted while its file dialog is open, and the
    # items stay mounted for the callbacks that disable them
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
                    rightSection=hotkey_kbd("graph-select-all"),
                ),
                dmc.MenuDivider(),
                dmc.MenuItem(
                    "Enable select multiple",
                    id="graph-enable-select-multiple-button",
                    n_clicks=0,
                    disabled=False,
                    rightSection=hotkey_kbd("graph-select-multiple"),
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
                    rightSection=hotkey_kbd("graph-deselect"),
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
                                dmc.MenuItem(
                                    "Set building block assignment colors",
                                    id="graph-bb-assignment-colors-modal-button",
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
    **{"aria-label": "Interaction mode"},
    data=[
        {"label": "Navigate", "value": "1"},
        {"label": "Manipulate", "value": "2"},
    ],
    value="1",
    fullWidth=True,
    color="var(--mantine-primary-color-filled)",
)


graph_vertex_type_select = dmc.Select(
    id="graph-vertex-type-select",
    **{"aria-label": "Vertex type"},
    className="menu-select",
    data=[],
    value=None,
    placeholder="Select vertex type",
    clearable=True,
    searchable=True,
)


graph_vertex_settings_popover = dmc.Popover(
    [
        dmc.PopoverTarget(
            dmc.Button(
                "Vertex settings",
                id="graph-vertex-settings-button",
                n_clicks=0,
                disabled=True,
            ),
        ),
        dmc.PopoverDropdown(
            dmc.Stack(
                [
                    dmc.Switch(
                        id="graph-neighbor-placement-switch",
                        label="Use neighbor placement",
                        withThumbIndicator=False,
                        checked=True,
                    ),
                    dmc.NumberInput(
                        id="graph-aligner-edge-input",
                        label="Aligner edge",
                        description="", # Which neighbor each aligner edge index points to
                        value=0,
                        min=0,
                        step=1,
                        allowNegative=False,
                        allowDecimal=False,
                    ),
                    dmc.Button(
                        "Apply",
                        id="graph-apply-vertex-settings-button",
                        n_clicks=0,
                    ),
                ],
                gap="xs",
            )
        ),
    ],
    id="graph-vertex-settings-popover",
    opened=False,
    width=260,
    position="top",
    withArrow=True,
)


graph_color_mode_control = dmc.SegmentedControl(
    id="graph-color-mode-control",
    **{"aria-label": "Color vertices by"},
    data=[
        {"label": "Vertex type", "value": COLOR_MODE_VERTEX_TYPE},
        {"label": "Building block", "value": COLOR_MODE_BB},
    ],
    value=COLOR_MODE_VERTEX_TYPE,
    fullWidth=True,
    color="var(--mantine-primary-color-filled)",
)


graph_menu = html.Div(
    [
        dmc.Group(
            children=[
                dmc.Title("Topology graph", order=3, className="menu-label"),
                dmc.Group(
                    [
                        graph_file_dropdown,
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
                with_tooltip(
                    graph_vertex_settings_popover,
                    id="graph-vertex-settings-tooltip",
                    label="Select vertices to change stk settings",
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
                graph_color_mode_control,
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
        type_panels,
        graph_downloads,
        graph_stk_graph_modal,
        graph_stk_code_modal,
        graph_vertex_colors_modal,
        graph_bb_colors_modal,
    ]
)
