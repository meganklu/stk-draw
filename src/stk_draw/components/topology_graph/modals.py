from dash import html
import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip


graph_stk_graph_menu = dmc.Group(
    children=[
        dmc.Select(
            id="graph-stk-graph-select",
            className="menu-select",
            data=[],
            placeholder="Select stk topology graph",
            clearable=True,
            searchable=True,
        ),
        with_tooltip(
            dmc.Button(
                "Open stk graph",
                id="graph-open-stk-graph-button",
                n_clicks=0,
            ),
            id="graph-open-stk-graph-tooltip",
            label="Select stk graph to open",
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
        dmc.CodeHighlight( # TODO: show documentation formatted correctly and hidden when none selected
            code="",
            id="graph-stk-graph-code-highlight",
            language="python",
            defaultExpanded=False,
            maxCollapsedHeight=500,
            withExpandButton=True,
            styles={"display": "none"},
        ),
    ],
    id="graph-stk-graph-modal",
    title="stk graph",
    size=800,
    centered=True,
    opened=False,
)


graph_stk_code_modal = dmc.Modal(
    [
        dmc.Group(
            children=[
                dmc.Button(
                    "Export stk code (.py)",
                    id="graph-export-stk-code-button",
                    n_clicks=0,
                ),
            ],
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        dmc.CodeHighlight(
            code="",
            id="graph-stk-code-highlight",
            language="python",
            defaultExpanded=False,
            maxCollapsedHeight=500,
            withCopyButton=True,
            withExpandButton=True,
        ),
    ],
    id="graph-stk-code-modal",
    title="stk code",
    size=800,
    centered=True,
    opened=False,
)


def graph_vertex_color_inputs(graph):
    children = []
    for vertex_type, (r, g, b) in graph.vertex_type_colors.items():
        children.append(
            dmc.ColorInput(
                id={"type": "graph-vertex-color-input", "vertex_type": vertex_type},
                label=vertex_type,
                value=f"rgb({r}, {g}, {b})",
                format="rgb",
            )
        )
    return dmc.SimpleGrid(children, cols={"base": 1, "sm": 2})


graph_vertex_colors_modal = dmc.Modal(
    [
        # Filled with the current graph's colors each time it opens
        html.Div(id="graph-vertex-colors-selector", children=[]),
    ],
    id="graph-vertex-colors-modal",
    title="Vertex type colors",
    size=500,
    opened=False,
    centered=True,
)
