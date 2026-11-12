from dash import html
import dash_mantine_components as dmc
from dash_iconify import DashIconify

from stk_utils.topology_types import topology_type_options
from components.file_dropdown import file_dropdown, file_downloads
from components.view_dropdown import view_dropdown, vertex_colors_modal
from components.building_blocks import building_blocks_modal, edit_bb_modal
from components.functional_groups import edit_fg_modal, add_fg_factory_modal, add_single_atom_fg_modal
from components.tooltip import with_tooltip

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

selection_buttons = dmc.ButtonGroup(
    [
        dmc.Button("Enable select multiple", id="select-multiple", n_clicks=0),
        with_tooltip(
            dmc.Button("Deselect", id="deselect-button", n_clicks=0),
            id="deselect-tooltip",
            label="No vertices/edges on the topology graph or atoms/bonds on the molecule to deselect"
        ),
    ],
    id="selection-buttons",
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


type_select = dmc.Select(
    id="type-select",
    className="menu-select",
    data=topology_type_options(),
    placeholder="Select topology graph type",
    allowDeselect=False,
    searchable=True,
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
                selection_buttons,
                dmc.Switch(id="sync-views-switch", label="Sync views", withThumbIndicator=False, checked=False),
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
        dmc.CodeHighlight(
            code="""
import numpy as np

from stk._internal.topology_graphs.cage.cage import Cage
from stk._internal.topology_graphs.cage.vertices import (
    LinearVertex,
    NonLinearVertex,
)
from stk._internal.topology_graphs.edge import Edge

class TwoPlusFour(Cage):
    _vertex_prototypes = (
        NonLinearVertex(0, np.array([0, 0, -1])),
        NonLinearVertex(1, np.array([0, 0, 1])),
        LinearVertex(2, np.array([2, 0, 0]), False),
        LinearVertex(3, np.array([-2, 0, 0]), False),
        LinearVertex(4, np.array([0, 2, 0]), False),
        LinearVertex(5, np.array([0, -2, 0]), False),
    )

    _edge_prototypes = (
        Edge(0, _vertex_prototypes[2], _vertex_prototypes[0]),
        Edge(1, _vertex_prototypes[2], _vertex_prototypes[1]),
        Edge(2, _vertex_prototypes[3], _vertex_prototypes[0]),
        Edge(3, _vertex_prototypes[3], _vertex_prototypes[1]),
        Edge(4, _vertex_prototypes[4], _vertex_prototypes[0]),
        Edge(5, _vertex_prototypes[4], _vertex_prototypes[1]),
        Edge(6, _vertex_prototypes[5], _vertex_prototypes[0]),
        Edge(7, _vertex_prototypes[5], _vertex_prototypes[1]),
    )

    _num_windows = 4
    _num_window_types = 1
            """,
            language="python",
            defaultExpanded=False,
            maxCollapsedHeight=500,
            withCopyButton=True,
            withExpandButton=True,
        ),
    ],
    id="stk-code-modal",
    title="stk Code",
    size=800,
    centered=True,
    opened=False,
)


graph_menu = dmc.Group(
    children=[
        html.Div("Topology graph", className="menu-label"),
        interaction_mode_control,
        type_select,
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
        dmc.Button(
            "Clean up",
            id="clean-up-button",
            n_clicks=0,
        ),
        dmc.Button(
            "Get stk code",
            id="stk-code-button",
            n_clicks=0,
        ),
        stk_code_modal,
    ],
    gap="sm",
    justify="center",
    className="menu-row",
)


bb_modal_stack = dmc.ModalStack(
    [
        building_blocks_modal,
        edit_bb_modal,
        edit_fg_modal,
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
        with_tooltip(
            optimize_dropdown,
            id="optimize-tooltip",
            label="Build molecule to optimize",
        ),
        dmc.Button(
            "Push optimization to topology graph",
            id="push-to-graph-button",
            n_clicks=0,
        ),
    ],
    gap="sm",
    className="menu-row",
)
