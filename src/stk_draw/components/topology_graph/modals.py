from dash import html
import dash_mantine_components as dmc

from components.common.tooltip import with_tooltip


stk_graphs_menu = dmc.Group(
    children=[
        dmc.Select(
            id="stk-graph-select",
            className="menu-select",
            data=[],
            placeholder="Select stk topology graph",
            clearable=True,
            searchable=True,
        ),
        with_tooltip(
            dmc.Button(
                "Open stk graph",
                id="open-stk-button",
                n_clicks=0,
            ),
            id="open-stk-tooltip",
            label="Select stk graph to open",
        ),
    ],
    gap="sm",
    justify="center",
    mb="xs",
    className="menu-row",
)


stk_graphs_modal = dmc.Modal(
    [
        stk_graphs_menu,
        dmc.CodeHighlight( # TODO: show documentation formatted correctly and hidden when none selected
            code="",
            id="stk-graph-code-highlight",
            language="python",
            defaultExpanded=False,
            maxCollapsedHeight=500,
            withExpandButton=True,
            styles={"display": "none"},
        ),
    ],
    id="stk-graph-modal",
    title="stk graph",
    size=800,
    centered=True,
    opened=False,
)


stk_code_modal = dmc.Modal(
    [
        dmc.Group(
            children=[
                dmc.Button(
                    "Export stk code (.py)",
                    id="export-stk-code-button",
                    n_clicks=0,
                ),
            ],
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        dmc.CodeHighlight(
            code="",
            id="stk-code-highlight",
            language="python",
            defaultExpanded=False,
            maxCollapsedHeight=500,
            withCopyButton=True,
            withExpandButton=True,
        ),
    ],
    id="stk-code-modal",
    title="stk code",
    size=800,
    centered=True,
    opened=False,
)


def vertex_color_selector(graph):
    children = []
    for vertex_type, (r, g, b) in graph.vertex_type_colors.items():
        children.append(
            dmc.ColorInput(
                id={"type": "vertex-color-input", "vertex_type": vertex_type},
                label=vertex_type,
                value=f"rgb({r}, {g}, {b})",
                format="rgb",
            )
        )
    return dmc.SimpleGrid(children, cols={"base": 1, "sm": 2})


vertex_colors_modal = dmc.Modal(
    [
        # Filled with the current graph's colors each time it opens
        html.Div(id="vertex-colors-selector", children=[]),
    ],
    id="vertex-colors-modal",
    title="Vertex type colors",
    size=500,
    opened=False,
    centered=True,
)
