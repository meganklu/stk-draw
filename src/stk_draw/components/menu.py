from dash import dcc, html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from stk_utils.topology_types import topology_type_options
from components.file_dropdown import file_dropdown, file_downloads, open_graph_file_item
from components.view_dropdown import view_dropdown, vertex_colors_modal
from components.selection_dropdown import selection_dropdown
from components.building_blocks import building_blocks_modal
from components.functional_groups import add_fg_factory_modal, add_single_atom_fg_modal
from components.tooltip import with_tooltip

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


graph_downloads = html.Div(
    [
        dcc.Download(id="download-stk-code"),
    ]
)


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


optimize_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Optimize",
                id="optimize-dropdown-button",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Collapser", id="collapser-button", n_clicks=0),
                dmc.MenuItem("MCHammer", id="mchammer-button", n_clicks=0),
                dmc.MenuItem("GFN-FF", id="gfnff-button", n_clicks=0),
            ]
        ),
    ],
    id="optimize-dropdown",
    position="bottom-start",
)

# TODO: reaction factory modal (add and edit reaction factories)
add_reaction_factory_dropdown = dmc.Menu(
    [
        dmc.MenuTarget(
            dmc.Button(
                "Add reaction factory",
                id="add-reaction-factory-button",
                rightSection=DashIconify(icon="radix-icons:chevron-down"),
            ),
            boxWrapperProps={"w": "100%"},
        ),
        dmc.MenuDropdown(
            [
                dmc.MenuItem("Add generic reaction factory", id="generic-reaction-factory-button", n_clicks=0),
                dmc.MenuItem("Add dative reaction factory", id="dative-reaction-factory-button", n_clicks=0),
            ]
        ),
    ],
    id="add-reaction-factory-dropdown",
    position="bottom-start",
)


type_select = dmc.Select(
    id="type-select",
    className="menu-select",
    label="Topology graph type",
    data=topology_type_options(),
    placeholder="Select topology graph type",
    allowDeselect=False,
    searchable=True,
)


nav_drawer = dmc.Drawer(
    title="stk-draw",
    id="nav-drawer",
    opened=False,
    keepMounted=True,
    children=[
        type_select,
    ],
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

menu_bar = dmc.Group([file_dropdown, view_dropdown], gap=0)

view_menu = html.Div(
    [
        dmc.Group(
            [
                menu_bar,
            ],
            gap="sm",
            mb="xs",
        ),
        file_downloads,
        vertex_colors_modal,
    ]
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




bb_modal_stack = dmc.ModalStack(
    [
        building_blocks_modal,
        add_fg_factory_modal,
        add_single_atom_fg_modal,
    ],
    id="bb-modal-stack",
)

bb_menu = html.Div(
    [
        dmc.Group(
            children=[
                html.Div("Building blocks", className="menu-label"),
                dmc.Select(
                    id="menu-bb-select",
                    className="menu-select",
                    data=[],
                    value=None,
                    placeholder="Select building block",
                    clearable=True,
                ),
            ],
            gap="sm",
            justify="center",
            mb="xs",
            className="menu-row",
        ),
        dmc.Group(
            children=[
                dmc.Button(
                    "Edit building blocks",
                    id="edit-bbs-button",
                    n_clicks=0,
                ),
                dmc.Button(
                    "Add new building block",
                    id="menu-add-bb-button",
                    n_clicks=0,
                ),
            ],
            gap="sm",
            justify="center",
            className="menu-row",
        ),
        bb_modal_stack,
    ]
)

mol_menu = dmc.Group(
    children=[
        html.Div("Molecule", className="menu-label"),
        dmc.Switch(
            id="sync-views-switch",
            label="Sync views",
            size="md",
            withThumbIndicator=False,
            checked=False,
            className="menu-label",
        ),
        with_tooltip(
            optimize_dropdown,
            id="optimize-tooltip",
            label="Build molecule to optimize",
        ),
    ],
    gap="sm",
    className="menu-row",
)
