import dash_bootstrap_components as dbc

from components.menu import bb_menu, graph_menu, mol_menu
from views.topology_graph import topology_graph_view
from views.stk_molecule import stk_molecule_view

bb_menu_card = dbc.Card(
    [
        dbc.CardHeader(
            bb_menu,
            class_name="menu-card-header",
        ),
        dbc.CardBody(
            dbc.CardImg(
                id="bb-image",
                src="",
                class_name="img-fluid",
            ),
            class_name="d-flex align-items-center justify-content-center",
            style={"minHeight": 0},
        )
    ],
    id="bb-menu-card",
    class_name="horizontal-card no-image",
    outline=True,
)

topology_graph_card = dbc.Card(
    [
        dbc.CardHeader(
            graph_menu,
            class_name="menu-card-header",
        ),
        dbc.CardBody(
            [topology_graph_view],
            style={"minHeight": 0},
        ),
    ],
    id="topology-graph-card",
    class_name="h-100",
    outline=True,
)

stk_molecule_card = dbc.Card(
    [
        dbc.CardHeader(
            mol_menu,
            class_name="menu-card-header"
        ),
        dbc.CardBody(
            [stk_molecule_view],
            style={"minHeight": 0},
        ),
    ],
    id="stk-molecule-card",
    class_name="h-100",
    outline=True,
)
