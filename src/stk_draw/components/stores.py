from dash import html, dcc

from stk_utils.stk_dict import mol_to_dict # TODO: remove once get rid of initial_mol

def graph_stores(initial_graph):
    return html.Div(
        id="graph-stores",
        children=[
            dcc.Store(id="graph", data=initial_graph.to_dict()),
            dcc.Store(id="selected-vertices", data=None),
            dcc.Store(id="selected-edge", data=None),
            dcc.Store(id="drag-origin", data=None),
            dcc.Store(
                id="drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
            ),
        ]
    )

def mol_stores(initial_mol, initial_building_blocks):
    return html.Div(
        id="mol-stores",
        children=[
            dcc.Store(id="mol", data=mol_to_dict(initial_mol)),
            dcc.Store(
                id="building-blocks",
                data=[
                    {"name": bb["name"], "mol": mol_to_dict(bb["mol"])}
                    for bb in initial_building_blocks
                ]
            ),
            dcc.Store(id="selected-atoms", data=None),
            dcc.Store(id="selected-bond", data=None),
            dcc.Store(id="optimizer", data=None),
        ]
    )

def view_stores(initial_tube_radius, initial_sphere_radius):
    return html.Div(
        id="view-stores",
        children=[
            dcc.Store(id="tube-radius", data=initial_tube_radius),
            dcc.Store(id="sphere-radius", data=initial_sphere_radius),
        ]
    )
