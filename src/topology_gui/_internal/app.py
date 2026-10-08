"""
App
=========


Plotly Dash app with callbacks.
"""

from dash import Dash, Input, Output, State, html, dcc, no_update, callback, ClientsideFunction
import dash_bootstrap_components as dbc
import dash_daq as daq
import dash_vtk

from topology_gui._internal.topology_graph.topology_graph import TopologyGraph
from topology_gui._internal.utilities.utilities import closest_vertex, closest_edge
from topology_gui._internal.mesh_states.topology_graph import tubes_mesh_state, spheres_mesh_state, highlight_vertex_mesh_state, highlight_edge_mesh_state, add_vertex_mesh_state

import numpy as np

from topology_gui._internal.demo_zr_cluster import initial_graph_dict

# GUI setup
app = Dash(__name__, external_stylesheets=[dbc.themes.YETI])
server = app.server

# TopologyGraph initialization with Zr cluster
initial_graph = TopologyGraph.from_dict(initial_graph_dict())

view = dash_vtk.View(
     id="view",
     pickingModes=["click"],
     children=[
        dash_vtk.GeometryRepresentation(
            id="tubes-rep",
            children=[
                dash_vtk.Mesh(
                    id="tubes-mesh",
                    state=tubes_mesh_state(initial_graph),
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="spheres-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="spheres-mesh",
                    state=spheres_mesh_state(initial_graph),
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="highlight-vertex-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="highlight-vertex-mesh",
                    state=highlight_vertex_mesh_state(initial_graph.get_vertex_info()[1][0]),
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="highlight-edge-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1], "opacity": 0.25},
            children=[
                dash_vtk.Mesh(
                    id="highlight-edge-mesh",
                    state=highlight_edge_mesh_state(initial_graph.get_vertex_info()[1][0], initial_graph.get_vertex_info()[1][1]),
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="add-vertex-rep",
            actor={"visibility": False},
            property={"color": [1, 1, 1]},
            children=[
                dash_vtk.Mesh(
                    id="add-vertex-mesh",
                    state=add_vertex_mesh_state([0, 0, 0]),
                )
            ],
        ),
     ],
)

app.layout = dbc.Container(
    fluid=True,
    style={"height": "100vh"},
    children=[
        dcc.Store(id="graph", data=initial_graph.to_dict()),
        dcc.Store(id="selected-vertex", data=None),
        dcc.Store(id="selected-edge", data=None),
        dbc.Row(
            children=[
                dbc.Col(
                    children=daq.ToggleSwitch(
                        id="add-vertex-mode-toggle",
                        value=False,
                        label="Add vertex mode",
                    )
                ),
                dbc.Col(
                    children=[
                        dcc.Slider(
                            -5, 5, 0.1,
                            id="x-slider",
                            marks=None,
                            value=0,
                            disabled=True
                        ),
                        dcc.Slider(
                            -5, 5, 0.1,
                            id="y-slider",
                            marks=None,
                            value=0,
                            disabled=True
                        ),
                        dcc.Slider(
                            -5, 5, 0.1,
                            id="z-slider",
                            marks=None,
                            value=0,
                            disabled=True
                        )
                    ]
                ),
                dbc.Col(
                    children=dcc.Button(
                        "Add vertex",
                        id="add-vertex-button",
                        n_clicks=0,
                        disabled=True
                
                    )
                ),
                dbc.Col(
                    children=dcc.Button(
                        "Delete",
                        id="delete-button",
                        n_clicks=0,
                        disabled=True
                        
                    )
                ),
            ],
            style={"height": "12%", "alignItems": "center"},
        ),
        html.Div(
            children=[
                html.Div(
                    style={"width": "100%", "height": "100%"},
                    children=[view],
                )
            ],
            style={"height": "88%"},
        ),
        html.Pre(
            id="tooltip",
            style={
                "position": "absolute",
                "bottom": "25px",
                "left": "25px",
                "zIndex": 1,
                "color": "white",
            },
        ),
    ],
)

# Interaction
@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertex", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("delete-button", "disabled", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("view", "clickInfo"),
    State("graph", "data"),
    State("selected-vertex", "data"),
    State("selected-edge", "data"),
    prevent_initial_call=True,
)
def select(info, graph_data, selected_vertex, selected_edge):
    if not info or "representationId" not in info:
        return no_update, no_update, no_update, no_update, no_update
    
    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("spheres-rep", "highlight-vertex-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position
        if selected_vertex is None:
            return (
                no_update,
                vertex_id,
                None,
                False,
                f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})"
            )
        if selected_vertex == vertex_id:
            # Deselect
            return no_update, None, None, True, ""

        # Create new edge
        graph.add_edge(selected_vertex, vertex_id)
        return (
            graph.to_dict(),
            None,
            [selected_vertex, vertex_id],
            False,
            f"Vertex {vertex_id}: ({x:.2f}, {y:.2f}, {z:.2f})\nAdded a new edge between vertex {selected_vertex} and vertex {vertex_id}"
        )
    
    if info["representationId"] in ("tubes-rep", "highlight-edge-rep"):
        edge_vertex_ids, _ = graph.get_edge_info()
        (vertex1_id, vertex2_id) = closest_edge(point, vertex_ids, vertex_positions, edge_vertex_ids)
        if selected_edge == [vertex1_id, vertex2_id]:
            # Deselect
            return no_update, None, None, True, ""
        num_connections = graph.get_edge(vertex1_id, vertex2_id).num_connections
        return (
            no_update,
            None,
            [vertex1_id, vertex2_id],
            False,
            f"Edge between vertex {vertex1_id} and vertex {vertex2_id} with {num_connections} connection(s)"
        )

@app.callback(
    Output("add-vertex-rep", "actor"),
    Output("x-slider", "disabled"),
    Output("y-slider", "disabled"),
    Output("z-slider", "disabled"),
    Output("add-vertex-button", "disabled"),
    Input("add-vertex-mode-toggle", "value")
)
def add_vertex_mode(mode):
    if mode:
        return (
            {"visibility": True},
            False,
            False,
            False,
            False
        )
    return (
        {"visibility": False},
        True,
        True,
        True,
        True
    )

@app.callback(
    Output("add-vertex-mesh", "state"),
    Input("x-slider", "value"),
    Input("y-slider", "value"),
    Input("z-slider", "value"),
)
def move_add_vertex(x, y, z):
    return add_vertex_mesh_state([x, y, z])

@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertex", "data", allow_duplicate=True),
    Output("delete-button", "disabled", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("add-vertex-button", "n_clicks"),
    State("graph", "data"),
    State("x-slider", "value"),
    State("y-slider", "value"),
    State("z-slider", "value"),
    prevent_initial_call=True
)
def add_vertex(n_clicks, graph_data, x, y, z):
    graph = TopologyGraph.from_dict(graph_data)
    vertex = graph.add_vertex([x, y, z], "", [0, 0, 0])
    return (
        graph.to_dict(),
        vertex.id,
        False,
        f"Added vertex {vertex.id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})"
    )

@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertex", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("delete-button", "disabled", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("delete-button", "n_clicks"),
    State("graph", "data"),
    State("selected-vertex", "data"),
    State("selected-edge", "data"),
    prevent_initial_call=True
)
def delete(n_clicks, graph_data, selected_vertex, selected_edge):
    graph = TopologyGraph.from_dict(graph_data)
    if selected_vertex is not None:
        graph.remove_vertex(selected_vertex)
        return (
            graph.to_dict(),
            None,
            no_update,
            True,
            f"Removed vertex {selected_vertex}"
        )
    graph.remove_edge(selected_edge[0], selected_edge[1])
    return (
        graph.to_dict(),
        no_update,
        None,
        True,
        f"Removed one connection of the edge between vertex {selected_edge[0]} and vertex {selected_edge[1]}",
    )

@app.callback(
    Output("tubes-mesh", "state"),
    Output("spheres-mesh", "state"),
    Output("highlight-vertex-mesh", "state"),
    Output("highlight-vertex-rep", "actor"),
    Output("highlight-edge-mesh", "state"),
    Output("highlight-edge-rep", "actor"),
    Input("graph", "data"),
    Input("selected-vertex", "data"),
    Input("selected-edge", "data")
)
def render(graph_data, selected_vertex, selected_edge):
    graph = TopologyGraph.from_dict(graph_data)
    if selected_vertex is None:
        if selected_edge is None:
            # No selected vertex or edge
            return (
                tubes_mesh_state(graph), 
                spheres_mesh_state(graph), 
                no_update, 
                {"visibility": False},
                no_update,
                {"visibility": False}
            )
        # Selected edge, no selected vertex
        return (
            tubes_mesh_state(graph),
            spheres_mesh_state(graph),
            no_update,
            {"visibility": False},
            highlight_edge_mesh_state(graph.get_vertex(selected_edge[0]).position, graph.get_vertex(selected_edge[1]).position),
            {"visibility": True}
        )
    # Selected vertex, no selected edge
    return (
        tubes_mesh_state(graph), 
        spheres_mesh_state(graph), 
        highlight_vertex_mesh_state(graph.get_vertex(selected_vertex).position),
        {"visibility": True},
        no_update,
        {"visibility": False}
    )

# app.clientside_callback(
#     ClientsideFunction(namespace="clientside", function_name="make_draggable"),
#     Output("graph", "data"),
#     Input(""

if __name__ == "__main__":
    app.run(debug=True)