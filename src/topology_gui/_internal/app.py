"""
App
=========


Plotly Dash app with callbacks.
"""

from dash import (
    Dash,
    Input,
    Output,
    State,
    html,
    dcc,
    no_update,
    ClientsideFunction,
)
import dash_bootstrap_components as dbc
import dash_vtk

from topology_gui._internal.topology_graph.topology_graph import TopologyGraph
from topology_gui._internal.utilities.utilities import (
    closest_vertex,
    closest_edge,
)
from topology_gui._internal.mesh_states.topology_graph import (
    tubes_mesh_state,
    spheres_mesh_state,
    highlight_vertex_mesh_state,
    highlight_edge_mesh_state,
)

import numpy as np
import json
import base64

from topology_gui._internal.demo_zr_cluster import initial_graph_dict

navigate_interaction = [
    {
        "button": 1,
        "action": "Rotate",
    },
    {
        "button": 2,
        "action": "Pan",
    },
    {
        "button": 3,
        "action": "Zoom",
        "scrollEnabled": True,
    },
    {
        "button": 1,
        "action": "Pan",
        "shift": True,
    },
    {
        "button": 1,
        "action": "Zoom",
        "alt": True,
    },
    {
        "button": 1,
        "action": "ZoomToMouse",
        "control": True,
    },
    {
        "button": 1,
        "action": "Roll",
        "alt": True,
        "shift": True,
    },
]

manipulate_interaction = [
    {
        "button": 3,
        "action": "Rotate",
    },
    {
        "button": 2,
        "action": "Pan",
    },
    {
        "action": "Zoom",
        "scrollEnabled": True,
    },
]

# GUI setup
app = Dash(
    __name__, title="topology-gui", external_stylesheets=[dbc.themes.YETI]
)
server = app.server

# TopologyGraph initialization with Zr cluster
initial_graph = TopologyGraph.from_dict(initial_graph_dict())

view = dash_vtk.View(
    id="view",
    pickingModes=["click"],
    interactorSettings=navigate_interaction,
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
                    state=highlight_vertex_mesh_state(
                        initial_graph.get_vertex_info()[1][0]
                    ),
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
                    state=highlight_edge_mesh_state(
                        initial_graph.get_vertex_info()[1][0],
                        initial_graph.get_vertex_info()[1][1],
                    ),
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
        dcc.Store(
            id="drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
        ),
        html.Div(
            [
                dbc.Row(
                    children=[
                        dbc.Col(
                            dbc.Input(
                                id="name-input",
                                placeholder="topology_graph",
                                value=initial_graph.name,
                                type="text",
                                size="lg",
                                readonly=True,
                                n_submit=0,
                            ),
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Edit name", id="name-button", type="submit"
                            )
                        ),
                    ],
                    align="center",
                    justify="start",
                ),
                dbc.Row(
                    children=[
                        dbc.Col(
                            dbc.DropdownMenu(
                                [
                                    dcc.Upload(
                                        id="upload-file",
                                        children=dbc.DropdownMenuItem(
                                            "Open from file", id="open-button"
                                        ),
                                        accept=".json",
                                    ),
                                    html.Div(
                                        [
                                            dbc.DropdownMenuItem(
                                                "Save to file",
                                                id="save-button",
                                            ),
                                            dcc.Download(id="download-file"),
                                        ]
                                    ),
                                ],
                                label="File",
                            ),
                            width="auto",
                        ),
                        dbc.Col(
                            [
                                dbc.RadioItems(
                                    id="interaction-mode-radios",
                                    className="btn-group",
                                    inputClassName="btn-check",
                                    labelClassName="btn btn-outline-primary",
                                    labelCheckedClassName="active",
                                    options=[
                                        {"label": "Navigate", "value": 1},
                                        {"label": "Manipulate", "value": 2},
                                    ],
                                    value=1,
                                ),
                            ],
                            className="radio-group",
                            width="auto",
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Add vertex",
                                id="add-vertex-button",
                                n_clicks=0,
                            ),
                            width="auto",
                        ),
                        dbc.Col(
                            dbc.Button(
                                "Delete",
                                id="delete-button",
                                n_clicks=0,
                                disabled=True,
                            ),
                            width="auto",
                        ),
                    ],
                    align="end",
                    justify="start",
                ),
            ],
            style={"height": "12%"},
        ),
        html.Div(
            children=[
                html.Div(
                    id="view-container",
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
    Output("tooltip", "children", allow_duplicate=True),
    Input("view", "clickInfo"),
    State("graph", "data"),
    State("selected-vertex", "data"),
    State("selected-edge", "data"),
    prevent_initial_call=True,
)
def select(info, graph_data, selected_vertex, selected_edge):
    if not info or "representationId" not in info:
        return no_update, no_update, no_update, no_update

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
                {"id": vertex_id, "position": vertex.position},
                None,
                f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            )
        if selected_vertex["id"] == vertex_id:
            # Deselect
            return no_update, None, None, ""

        # Create new edge
        graph.add_edge(selected_vertex["id"], vertex_id)
        return (
            graph.to_dict(),
            None,
            [selected_vertex["id"], vertex_id],
            f"Vertex {vertex_id}: ({x:.2f}, {y:.2f}, {z:.2f})\nAdded a new edge between vertex {selected_vertex['id']} and vertex {vertex_id}",
        )

    if info["representationId"] in ("tubes-rep", "highlight-edge-rep"):
        edge_vertex_ids, _ = graph.get_edge_info()
        (vertex1_id, vertex2_id) = closest_edge(
            point, vertex_ids, vertex_positions, edge_vertex_ids
        )
        if selected_edge == [vertex1_id, vertex2_id]:
            # Deselect
            return no_update, None, None, ""
        num_connections = graph.get_edge(
            vertex1_id, vertex2_id
        ).num_connections
        return (
            no_update,
            None,
            [vertex1_id, vertex2_id],
            f"Edge between vertex {vertex1_id} and vertex {vertex2_id} with {num_connections} connection(s)",
        )

    return no_update, no_update, no_update, no_update


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertex", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("delete-button", "n_clicks"),
    State("graph", "data"),
    State("selected-vertex", "data"),
    State("selected-edge", "data"),
    prevent_initial_call=True,
)
def delete(n_clicks, graph_data, selected_vertex, selected_edge):
    graph = TopologyGraph.from_dict(graph_data)
    if selected_vertex is not None:
        graph.remove_vertex(selected_vertex["id"])
        return (
            graph.to_dict(),
            None,
            no_update,
            f"Removed vertex {selected_vertex['id']}",
        )
    graph.remove_edge(selected_edge[0], selected_edge[1])
    return (
        graph.to_dict(),
        no_update,
        None,
        f"Removed one connection of the edge between vertex {selected_edge[0]} and vertex {selected_edge[1]}",
    )


@app.callback(
    Output("delete-button", "disabled"),
    Input("selected-vertex", "data"),
    Input("selected-edge", "data"),
)
def enable_delete(selected_vertex, selected_edge):
    if selected_vertex or selected_edge:
        return False
    return True


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertex", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("add-vertex-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def add_vertex(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    vertex = graph.add_vertex([0, 0, 0], "Vertex", [0, 0, 0])
    x, y, z = vertex.position
    return (
        graph.to_dict(),
        {"id": vertex.id, "position": vertex.position},
        f"Added vertex {vertex.id}: ({x:.2f}, {y:.2f}, {z:.2f})",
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
    Input("selected-edge", "data"),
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
                {"visibility": False},
            )
        # Selected edge, no selected vertex
        return (
            tubes_mesh_state(graph),
            spheres_mesh_state(graph),
            no_update,
            {"visibility": False},
            highlight_edge_mesh_state(
                graph.get_vertex(selected_edge[0]).position,
                graph.get_vertex(selected_edge[1]).position,
            ),
            {"visibility": True},
        )
    # Selected vertex, no selected edge
    return (
        tubes_mesh_state(graph),
        spheres_mesh_state(graph),
        highlight_vertex_mesh_state(selected_vertex["position"]),
        {"visibility": True},
        no_update,
        {"visibility": False},
    )


@app.callback(
    Output("view", "interactorSettings"),
    Input("interaction-mode-radios", "value"),
)
def update_interaction_mode(mode):
    if mode == 1:
        return navigate_interaction
    return manipulate_interaction


app.clientside_callback(
    ClientsideFunction(namespace="clientside", function_name="set_drag_info"),
    Output("view-container", "id"),
    Input("view-container", "id"),
    Input("view", "id"),
    Input("interaction-mode-radios", "value"),
    Input("selected-vertex", "data"),
    prevent_initial_call=True,
)


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertex", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("drag-info", "data"),
    State("graph", "data"),
    State("selected-vertex", "data"),
    prevent_initial_call=True,
)
def move_vertex(drag, graph_data, selected_vertex):
    graph = TopologyGraph.from_dict(graph_data)

    if selected_vertex is None:
        return no_update, no_update, no_update

    vertex = graph.get_vertex(selected_vertex["id"])
    x, y, z = vertex.position
    dx = drag["dx"]
    dy = drag["dy"]
    dz = drag["dz"]
    vertex.position = [x + dx, y + dy, z + dz]
    x, y, z = vertex.position

    if drag["dragging"]:
        return (
            graph.to_dict(),
            {"id": selected_vertex["id"], "position": vertex.position},
            f"Moved vertex {selected_vertex['id']} to ({x:.2f}, {y:.2f}, {z:.2f})",
        )
    return (
        graph.to_dict(),
        None,
        f"Moved vertex {selected_vertex['id']} to ({x:.2f}, {y:.2f}, {z:.2f})",
    )


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("name-input", "readonly"),
    Output("name-button", "children"),
    Input("name-button", "n_clicks"),
    Input("name-input", "n_submit"),
    State("name-input", "readonly"),
    State("name-input", "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def edit_name(
    button_n_clicks, input_n_submit, input_readonly, name, graph_data
):
    if input_readonly:
        # Clicking button or double clicking input turns on input
        return no_update, False, "Save name"
    # Change graph name
    graph = TopologyGraph.from_dict(graph_data)
    graph.name = name
    return (graph.to_dict(), True, "Edit name")


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("name-input", "value"),
    Output("selected-vertex", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("upload-file", "contents"),
    Input("upload-file", "filename"),
    prevent_initial_call=True,
)
def open_from_file(contents, filename):
    if contents:
        content_type, content_string = contents.split(",")
        graph_data_string = base64.b64decode(content_string)
        try:
            graph_data = json.loads(graph_data_string)
            graph = TopologyGraph.from_dict(graph_data)
            return (
                graph.to_dict(),
                graph.name,
                None,
                None,
                f"Opened topology graph from file {filename}",
            )
        except Exception as e:
            print(e)
            return (
                no_update,
                no_update,
                no_update,
                no_update,
                f"Unable to open file {filename}",
            )
    return no_update, no_update, no_update, no_update, no_update


@app.callback(
    Output("download-file", "data"),
    Output("tooltip", "children", allow_duplicate=True),
    Input("save-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def save_to_file(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        dict(
            content=json.dumps(graph_data, indent=4),
            filename=f"{graph.name}.json",
        ),
        f"Saved topology graph to file {graph.name}.json",
    )


if __name__ == "__main__":
    app.run(debug=True)
