from dash import html
import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip
from utils.text import class_name_text


graph_stk_graph_menu = dmc.Group(
    children=[
        dmc.Select(
            id="graph-stk-graph-select",
            **{"aria-label": "stk topology graph"},
            className="menu-select",
            data=[],
            placeholder="Select stk topology graph",
            clearable=True,
            searchable=True,
        ),
        with_tooltip(
            dmc.Button(
                html.Span(["Open ", html.I("stk"), " graph"]),
                id="graph-open-stk-graph-button",
                n_clicks=0,
            ),
            id="graph-open-stk-graph-tooltip",
            label=["Select ", html.I("stk"), " graph to open"],
        ),
    ],
    gap="sm",
    justify="center",
    mb="xs",
    className="menu-row",
)


graph_stk_graph_modal = dmc.Modal(
    [
        graph_stk_graph_menu,
        dmc.ScrollArea(
            # Filled with the selected stk graph's docs rendered from rst
            children=[dmc.Stack(id="graph-stk-graph-docs", children=[], gap="sm")],
            id="graph-stk-graph-docs-scroll",
            type="hover",
            h=0,
        ),
    ],
    id="graph-stk-graph-modal",
    title=[html.I("stk"), " graph"],
    size="lg",
    centered=True,
    opened=False,
)


graph_new_confirm_modal = dmc.Modal(
    [
        dmc.Text(
            "A new empty topology graph replaces the current topology graph. This can't be undone.",
            mb="md",
        ),
        dmc.Group(
            [
                dmc.Button(
                    "Cancel",
                    id="graph-new-confirm-cancel-button",
                    variant="default",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Replace topology graph",
                    id="graph-new-confirm-button",
                    color="red",
                    n_clicks=0,
                ),
            ],
            className="modal-footer",
            justify="flex-end",
        ),
    ],
    id="graph-new-confirm-modal",
    title="New topology graph",
    centered=True,
    opened=False,
)


def graph_vertex_color_inputs(graph):
    children = []
    for vertex_type, (r, g, b) in graph.vertex_type_colors.items():
        children.append(
            dmc.ColorInput(
                id={"type": "graph-vertex-color-input", "vertex_type": vertex_type},
                label=class_name_text(vertex_type),
                value=f"rgb({r}, {g}, {b})",
                format="rgb",
            )
        )
    return dmc.SimpleGrid(children, cols={"base": 1, "sm": 2})


graph_vertex_colors_modal = dmc.Modal(
    [
        # Filled with the current graph's colors each time it opens
    ],
    id="graph-vertex-colors-modal",
    title="Vertex type colors",
    size="sm",
    opened=False,
    centered=True,
)


def graph_bb_color_inputs(colors):
    """
    colors: building block name -> [r, g, b], and None -> the unassigned
    vertex color (see bb_colors).
    """
    children = []
    for name, (r, g, b) in colors.items():
        if name is None:
            continue
        children.append(
            dmc.ColorInput(
                id={"type": "graph-bb-color-input", "bb": name},
                label=name,
                value=f"rgb({r}, {g}, {b})",
                format="rgb",
            )
        )
    r, g, b = colors[None]
    children.append(
        dmc.ColorInput(
            # Pattern-matching like the other inputs, since it is only in
            # the layout while the modal is open
            id={"type": "graph-bb-unassigned-color-input", "index": 0},
            label="Unassigned vertices",
            value=f"rgb({r}, {g}, {b})",
            format="rgb",
        )
    )
    return dmc.SimpleGrid(children, cols={"base": 1, "sm": 2})


graph_bb_colors_modal = dmc.Modal(
    [
        # Filled with the building blocks' colors each time it opens
    ],
    id="graph-bb-colors-modal",
    title="Building block assignment colors",
    size="sm",
    opened=False,
    centered=True,
)
