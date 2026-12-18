from dash import dcc, html
import dash_mantine_components as dmc

from components.common.menus import (
    icon_bar_divider,
    icon_button,
    icon_tooltip,
    radius_menu_items,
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


# New graph: empty, or from stk
graph_new_menu = dmc.Menu(
    [
        dmc.MenuTarget(
            icon_tooltip(
                icon_button("graph-new-menu-button", "tabler:file-plus", "New graph"),
                "New graph",
            ),
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Empty graph", id="graph-new-button", n_clicks=0),
                dmc.MenuItem(
                    "From stk",
                    id="graph-stk-graph-modal-button",
                    n_clicks=0,
                    rightSection=hotkey_kbd("graph-stk-graph-modal"),
                ),
            ]
        ),
    ],
    id="graph-new-menu",
    position="bottom-end",
)


# Toggle: its icon, color and tooltip are set in
# callbacks/topology_graph/selection.py
graph_select_multiple_button = icon_tooltip(
    icon_button(
        "graph-select-multiple-button",
        "tabler:layers-off",
        "Select multiple",
        **{"aria-pressed": "false"},
    ),
    "",
    id="graph-select-multiple-tooltip",
)


# Color mode for vertices and set mode colors
graph_colors_popover = dmc.Popover(
    [
        dmc.PopoverTarget(
            icon_tooltip(
                icon_button("graph-colors-button", "tabler:palette", "Colors"),
                "Colors",
            ),
        ),
        dmc.PopoverDropdown(
            dmc.RadioGroup(
                dmc.Stack(
                    [
                        dmc.Group(
                            [
                                dmc.Radio(value=mode, label=label),
                                icon_tooltip(
                                    icon_button(
                                        button_id,
                                        "tabler:pencil",
                                        f"Set {label.lower()} colors",
                                        size="md",
                                    ),
                                    f"Set {label.lower()} colors",
                                ),
                            ],
                            justify="space-between",
                            gap="lg",
                            wrap="nowrap",
                            className="menu-popover-row",
                        )
                        for mode, label, button_id in (
                            (
                                COLOR_MODE_VERTEX_TYPE,
                                "Vertex type",
                                "graph-vertex-colors-modal-button",
                            ),
                            (
                                COLOR_MODE_BB,
                                "Building block",
                                "graph-bb-assignment-colors-modal-button",
                            ),
                        )
                    ],
                    gap=0,
                ),
                id="graph-color-mode-control",
                label="Color vertices by",
                value=COLOR_MODE_VERTEX_TYPE,
            ),
            className="menu-popover",
        ),
    ],
    id="graph-colors-popover",
    position="bottom-end",
    trapFocus=True,
)


graph_radius_menu = dmc.Menu(
    [
        dmc.MenuTarget(
            icon_tooltip(
                icon_button(
                    "graph-radius-menu-button",
                    "tabler:adjustments-horizontal",
                    "Sphere and tube size",
                ),
                "Sphere and tube size",
            ),
        ),
        dmc.MenuDropdown(radius_menu_items("graph")),
    ],
    id="graph-radius-menu",
    position="bottom-end",
)


graph_icon_bar = dmc.Group(
    [
        graph_new_menu,
        icon_bar_divider(),
        graph_select_multiple_button,
        icon_tooltip(
            icon_button(
                "graph-select-all-button", "tabler:select-all", "Select all"
            ),
            ["Select all ", hotkey_kbd("graph-select-all")],
        ),
        icon_tooltip(
            icon_button(
                "graph-deselect-button",
                "tabler:deselect",
                "Deselect",
                disabled=True,
            ),
            ["Deselect ", hotkey_kbd("graph-deselect")],
        ),
        icon_bar_divider(),
        icon_tooltip(
            icon_button(
                "graph-reset-camera-button", "tabler:zoom-scan", "Fit to view"
            ),
            "Fit to view",
        ),
        graph_colors_popover,
        graph_radius_menu,
    ],
    gap="sm",
    wrap="nowrap",
    className="icon-bar",
)


# Kept outside the menus, which can unmount their contents when closed
graph_downloads = html.Div(
    [
        dcc.Download(id="graph-file-download"),
        dcc.Download(id="graph-stk-code-download"),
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


graph_menu = html.Div(
    [
        dmc.Group(
            children=[
                dmc.Title("Topology graph", order=3, className="menu-label"),
                graph_icon_bar,
            ],
            gap="sm",
            justify="space-between",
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
