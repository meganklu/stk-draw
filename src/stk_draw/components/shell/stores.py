from dash import html, dcc


def graph_stores(initial_graph_data):
    return html.Div(
        id="graph-stores",
        children=[
            dcc.Store(id="graph", data=initial_graph_data),
            dcc.Store(id="graph-selected-vertices", data=None),
            dcc.Store(id="graph-selected-edges", data=None),
            dcc.Store(id="graph-select-multiple", data=False),
            dcc.Store(id="graph-drag-origin", data=None),
            dcc.Store(
                id="graph-drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
            ),
        ]
    )

def mol_stores():
    return html.Div(
        id="mol-stores",
        children=[
            dcc.Store(id="mol", data=None),
            dcc.Store(id="mol-selected-atoms", data=None),
            dcc.Store(id="mol-selected-bonds", data=None),
            dcc.Store(id="mol-optimizer", data=None),
        ]
    )


def app_stores(initial_tube_radius, initial_sphere_radius):
    return html.Div(
        id="app-stores",
        children=[
            dcc.Store(id="tube-radius", data=initial_tube_radius),
            dcc.Store(id="sphere-radius", data=initial_sphere_radius),
            # Set by assets/vtk_utils.js once each view has finished mounting
            dcc.Store(id="graph-view-settled"),
            dcc.Store(id="mol-view-settled"),
            dcc.Store(id="bb-view-settled"),
            dcc.Store(id="last-notification", data=None),
        ]
    )


def bb_stores(initial_bb_data):
    return html.Div(
        id="bb-stores",
        children=[
            dcc.Store(
                id="bbs",
                data=initial_bb_data
            ),
            dcc.Store(id="bb-selected", data=""),
            dcc.Store(id="bb-random-seed", data=0),
            dcc.Store(id="bb-rendered-atomlite", data=None),
            dcc.Store(id="bb-selected-atoms", data=None),
        ]
    )
