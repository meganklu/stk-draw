from dash import html, dcc


def graph_stores(initial_graph_data):
    return html.Div(
        id="graph-stores",
        children=[
            dcc.Store(id="graph", data=initial_graph_data),
            dcc.Store(id="selected-vertices", data=None),
            dcc.Store(id="selected-edges", data=None),
            dcc.Store(id="select-multiple", data=False),
            dcc.Store(id="drag-origin", data=None),
            dcc.Store(
                id="drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
            ),
        ]
    )

def mol_stores(initial_bb_data):
    return html.Div(
        id="mol-stores",
        children=[
            dcc.Store(id="mol", data=None),
            dcc.Store(
                id="mol-building-blocks",
                data=initial_bb_data
            ),
            dcc.Store(id="selected-atoms", data=None),
            dcc.Store(id="selected-bonds", data=None),
            dcc.Store(id="optimizer", data=None),
        ]
    )


def view_stores(initial_tube_radius, initial_sphere_radius):
    return html.Div(
        id="view-stores",
        children=[
            dcc.Store(id="tube-radius", data=initial_tube_radius),
            dcc.Store(id="sphere-radius", data=initial_sphere_radius),
            # Set by assets/vtk_utils.js once each view has finished mounting
            dcc.Store(id="topology-graph-view-settled"),
            dcc.Store(id="stk-molecule-view-settled"),
            dcc.Store(id="building-block-view-settled"),
            # Last seen building blocks modal tab/open state (determine which tab was just left)
            dcc.Store(id="bb-modal-previous-state"),
            dcc.Store(id="last-notification", data=None),
        ]
    )


def bb_stores(initial_bb_data):
    return html.Div(
        id="bb-stores",
        children=[
            dcc.Store(
                id="building-blocks",
                data=initial_bb_data
            ),
            dcc.Store(id="selected-bb", data=""),
            dcc.Store(id="random-seed", data=0),
            dcc.Store(id="rendered-bb-atomlite", data=None),
            dcc.Store(id="selected-bb-atoms", data=None),
            dcc.Store(id="selected-bb-fgs", data=None),
        ]
    )
