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
from dash_extensions import EventListener
import dash_vtk

from topology_gui._internal.topology_graph.topology_graph import TopologyGraph
from topology_gui._internal.utilities.utilities import (
    closest_vertex,
    closest_edge,
)

from topology_gui._internal.mesh_states.topology_graph import (
    tubes_mesh_state,
    spheres_mesh_state,
    highlight_vertices_mesh_state,
    highlight_edge_mesh_state,
)
from topology_gui._internal.gui_settings.interaction_modes import (
    navigate_interaction,
    manipulate_interaction,
)

import numpy as np
import json
import base64

from topology_gui._internal.demo_zr_cluster import initial_graph_dict

# GUI setup
app = Dash(
    __name__, title="topology-gui", external_stylesheets=[dbc.themes.YETI]
)
server = app.server

# TopologyGraph initialization with Zr cluster
initial_graph = TopologyGraph.from_dict(initial_graph_dict())
initial_tube_radius = 0.05
initial_sphere_radius = 0.1

view = dash_vtk.View(
    id="view",
    pickingModes=["click"],
    interactorSettings=navigate_interaction,
    background=[1, 1, 1],
    triggerResetCamera=0,
    children=[
        dash_vtk.GeometryRepresentation(
            id="tubes-rep",
            children=[
                dash_vtk.Mesh(
                    id="tubes-mesh",
                    state=tubes_mesh_state(initial_graph, initial_tube_radius),
                )
            ],
        ),
        dash_vtk.GeometryRepresentation(
            id="spheres-rep",
            mapper={"colorMode": 2},
            children=[
                dash_vtk.Mesh(
                    id="spheres-mesh",
                    state=spheres_mesh_state(
                        initial_graph, initial_sphere_radius
                    ),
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
                    state=highlight_vertices_mesh_state(
                        initial_graph.get_vertex_info()[1][0],
                        initial_sphere_radius,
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
                        initial_tube_radius,
                    ),
                )
            ],
        ),
    ],
)

name_row = dbc.Row(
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
        dbc.Col(dbc.Button("Edit name", id="name-button", type="submit")),
    ],
    align="center",
    justify="start",
)

file_dropdown = dbc.DropdownMenu(
    [
        dcc.Upload(
            id="upload-file",
            children=dbc.DropdownMenuItem("Open from file", id="open-button"),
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
    id="file-dropdown",
    label="File",
)

def clamp(x): 
  return max(0, min(x, 255))

def rgb_to_hexadecimal(rgb):
    return "#{0:02x}{1:02x}{2:02x}".format(clamp(rgb[0]), clamp(rgb[1]), clamp(rgb[2]))

def vertex_color_selector(graph):
    children = []
    for type, color in graph.type_colors.items():
        children.append(
            dbc.Col(
                [
                    dbc.Label(type),
                    dbc.Input(
                        type="color",
                        id=f"{type}-color",
                        value=rgb_to_hexadecimal(color),
                        style={"width": 75, "height": 50},
                    ),
                ],
                class_name="d-flex flex-column align-items-center"
            )
        )
    return dbc.Row(
        children,
        class_name="row-cols-1 row-cols-md-2 g-3"
    )

vertex_colors_modal = dbc.Modal(
    [
        dbc.ModalHeader(dbc.ModalTitle("Vertex type colors")),
        dbc.ModalBody(
            id="vertex-colors-modal-body", 
            children=vertex_color_selector(initial_graph)
        ),
        dbc.ModalFooter([
            dbc.Button("Cancel", id="cancel-vertex-colors-modal", outline=True, n_clicks=0),
            dbc.Button("Save and close", id="close-vertex-colors-modal", class_name="ms-auto", n_clicks=0)
        ])
    ],
    id="vertex-colors-modal",
    is_open=False
)

appearance_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem(
            "Increase tube radius", id="increase-tube-radius-button"
        ),
        dbc.DropdownMenuItem(
            "Decrease tube radius",
            id="decrease-tube-radius-button",
            disabled=False,
        ),
        dbc.DropdownMenuItem(
            "Reset tube radius", id="reset-tube-radius-button"
        ),
        dbc.DropdownMenuItem(divider=True),
        dbc.DropdownMenuItem(
            "Increase sphere radius", id="increase-sphere-radius-button"
        ),
        dbc.DropdownMenuItem(
            "Decrease sphere radius",
            id="decrease-sphere-radius-button",
            disabled=False,
        ),
        dbc.DropdownMenuItem(
            "Reset sphere radius", id="reset-sphere-radius-button"
        ),
        dbc.DropdownMenuItem(divider=True),
        dbc.DropdownMenuItem(
            "Edit vertex type colors",
            id="open-vertex-colors-modal",
            n_clicks=0
        ),
        vertex_colors_modal
    ],
    id="appearance-dropdown",
    direction="end",
    label="Appearance",
)

view_dropdown = dbc.DropdownMenu(
    [
        dbc.DropdownMenuItem("Reset camera", id="reset-camera-button"),
        appearance_dropdown,
    ],
    id="view-dropdown",
    label="View",
)

interaction_mode_radios = dbc.RadioItems(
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
)

selection_buttons = dbc.ButtonGroup(
    [
        dbc.Button("Enable select multiple", id="select-multiple", n_clicks=0),
        dbc.Button("Deselect", id="deselect-button", n_clicks=0, value=True),
    ],
    id="selection-buttons",
)

menu_row = dbc.Row(
    children=[
        dbc.Col(
            file_dropdown,
            width="auto",
        ),
        dbc.Col(
            view_dropdown,
            width="auto",
        ),
        dbc.Col(
            interaction_mode_radios,
            class_name="radio-group",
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
        dbc.Col(
            selection_buttons,
            width="auto",
        ),
    ],
    align="end",
    justify="start",
)

app.layout = dbc.Container(
    fluid=True,
    style={"height": "100vh"},
    children=[
        dcc.Store(id="graph", data=initial_graph.to_dict()),
        dcc.Store(id="selected-vertices", data=None),
        dcc.Store(id="selected-edge", data=None),
        dcc.Store(
            id="drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
        ),
        dcc.Store(id="tube-radius", data=initial_tube_radius),
        dcc.Store(id="sphere-radius", data=initial_sphere_radius),
        EventListener(
            id="shift-listener",
            events=[
                {"event": "keydown", "props": ["type", "key", "shiftKey"]},
                {"event": "keyup", "props": ["type", "key", "shiftKey"]},
            ],
        ),
        html.Div(
            [
                name_row,
                menu_row,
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
        dbc.Alert(
            id="tooltip",
            color="info",
            is_open=False,
            fade=False,
            style={
                "position": "fixed",
                "bottom": "25px",
                "left": "25px",
                "zIndex": 1,
                "whiteSpace": "pre-line",
            },
        ),
    ],
)


# Interaction
@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("view", "clickInfo"),
    State("select-multiple", "children"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edge", "data"),
    State("drag-info", "data"),
    prevent_initial_call=True,
)
def select(
    info, select_multiple, graph_data, selected_vertices, selected_edge, drag
):
    if not info or "representationId" not in info or drag["dragging"]:
        return no_update, no_update, no_update, no_update

    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("spheres-rep", "highlight-vertex-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position
        if selected_vertices is None:
            return (
                no_update,
                [vertex_id],
                None,
                f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            )
        if vertex_id in selected_vertices:
            # Deselect
            selected_vertices.remove(vertex_id)
            return (no_update, selected_vertices or None, None, "")

        if select_multiple == "Disable select multiple":
            selected_vertices.append(vertex_id)
            return (
                no_update,
                selected_vertices,
                None,
                f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            )

        # Create new edge
        graph.add_edge(selected_vertices[0], vertex_id)
        return (
            graph.to_dict(),
            None,
            [selected_vertices[0], vertex_id],
            f"Vertex {vertex_id}: ({x:.2f}, {y:.2f}, {z:.2f})\nAdded a new edge between vertex {selected_vertices[0]} and vertex {vertex_id}",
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
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("delete-button", "n_clicks"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edge", "data"),
    prevent_initial_call=True,
)
def delete(n_clicks, graph_data, selected_vertices, selected_edge):
    graph = TopologyGraph.from_dict(graph_data)
    if selected_vertices is not None:
        for id in selected_vertices:
            graph.remove_vertex(id)
        return (
            graph.to_dict(),
            None,
            no_update,
            f"Removed vertices {selected_vertices}",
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
    Input("selected-vertices", "data"),
    Input("selected-edge", "data"),
)
def enable_delete(selected_vertices, selected_edge):
    if selected_vertices or selected_edge:
        return False
    return True


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("add-vertex-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def add_vertex(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    vertex = graph.add_vertex([0, 0, 0], "Vertex")
    x, y, z = vertex.position
    return (
        graph.to_dict(),
        [vertex.id],
        f"Added vertex {vertex.id}: ({x:.2f}, {y:.2f}, {z:.2f})",
    )


@app.callback(
    Output("tubes-mesh", "state"),
    Output("spheres-mesh", "state"),
    Input("graph", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
)
def render_graph(graph_data, tube_radius, sphere_radius):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        tubes_mesh_state(graph, tube_radius),
        spheres_mesh_state(graph, sphere_radius),
    )


@app.callback(
    Output("highlight-vertex-mesh", "state"),
    Output("highlight-vertex-rep", "actor"),
    Input("selected-vertices", "data"),
    Input("sphere-radius", "data"),
    Input("graph", "data"),
)
def render_selected_vertices(selected_vertices, sphere_radius, graph_data):
    if selected_vertices is None:
        return no_update, {"visibility": False}
    graph = TopologyGraph.from_dict(graph_data)
    positions = []
    for id in selected_vertices:
        positions.append(graph.get_vertex(id).position)
    return highlight_vertices_mesh_state(positions, sphere_radius), {
        "visibility": True
    }


@app.callback(
    Output("highlight-edge-mesh", "state"),
    Output("highlight-edge-rep", "actor"),
    Input("selected-edge", "data"),
    Input("tube-radius", "data"),
    State("graph", "data"),
)
def render_selected_edge(selected_edge, tube_radius, graph_data):
    if selected_edge is None:
        return no_update, {"visibility": False}
    graph = TopologyGraph.from_dict(graph_data)
    return (
        highlight_edge_mesh_state(
            graph.get_vertex(selected_edge[0]).position,
            graph.get_vertex(selected_edge[1]).position,
            tube_radius,
        ),
        {"visibility": True},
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
    prevent_initial_call=True,
)


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("drag-info", "data"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    prevent_initial_call=True,
)
def move_vertex(drag, graph_data, selected_vertices):
    graph = TopologyGraph.from_dict(graph_data)

    if selected_vertices is None:
        return no_update, no_update, no_update

    dx = drag["dx"]
    dy = drag["dy"]
    dz = drag["dz"]
    tooltip = []

    for id in selected_vertices:
        vertex = graph.get_vertex(id)
        x, y, z = vertex.position
        vertex.position = [x + dx, y + dy, z + dz]
        x, y, z = vertex.position
        tooltip.append(f"Moved vertex {id} to ({x:.2f}, {y:.2f}, {z:.2f})")

    if drag["dragging"]:
        return (graph.to_dict(), no_update, "\n".join(tooltip))
    return (graph.to_dict(), None, "\n".join(tooltip))


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("name-input", "readonly"),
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
        # Clicking button turns on input
        return no_update, False
    # Change graph name
    graph = TopologyGraph.from_dict(graph_data)
    graph.name = name
    return graph.to_dict(), True


@app.callback(
    Output("name-button", "children"),
    Input("name-input", "readonly"),
)
def name_button_text(readonly):
    if readonly:
        return "Edit name"
    return "Save name"


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("name-input", "value"),
    Output("selected-vertices", "data", allow_duplicate=True),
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


@app.callback(Output("tooltip", "is_open"), Input("tooltip", "children"))
def open_tooltip(content):
    if content:
        return True
    return False


@app.callback(
    Output("view", "triggerResetCamera"),
    Input("reset-camera-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_camera(n_clicks):
    return n_clicks


@app.callback(
    Output("tube-radius", "data", allow_duplicate=True),
    Input("increase-tube-radius-button", "n_clicks"),
    State("tube-radius", "data"),
    prevent_initial_call=True,
)
def increase_tube_radius(n_clicks, tube_radius):
    return tube_radius + 0.01


@app.callback(
    Output("tube-radius", "data", allow_duplicate=True),
    Input("decrease-tube-radius-button", "n_clicks"),
    State("tube-radius", "data"),
    prevent_initial_call=True,
)
def decrease_tube_radius(n_clicks, tube_radius):
    if tube_radius > 0.01:
        return tube_radius - 0.01
    return no_update


@app.callback(
    Output("sphere-radius", "data", allow_duplicate=True),
    Input("increase-sphere-radius-button", "n_clicks"),
    State("sphere-radius", "data"),
    prevent_initial_call=True,
)
def increase_sphere_radius(n_clicks, sphere_radius):
    return sphere_radius + 0.01


@app.callback(
    Output("sphere-radius", "data", allow_duplicate=True),
    Input("decrease-sphere-radius-button", "n_clicks"),
    State("sphere-radius", "data"),
    prevent_initial_call=True,
)
def decrease_sphere_radius(n_clicks, sphere_radius):
    if sphere_radius > 0.01:
        return sphere_radius - 0.01
    return no_update


@app.callback(
    Output("tube-radius", "data", allow_duplicate=True),
    Input("reset-tube-radius-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_tube_radius(n_clicks):
    return initial_tube_radius


@app.callback(
    Output("sphere-radius", "data", allow_duplicate=True),
    Input("reset-sphere-radius-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_sphere_radius(n_clicks):
    return initial_sphere_radius


@app.callback(
    Output("decrease-tube-radius-button", "disabled"),
    Input("tube-radius", "data"),
)
def enable_decrease_tube_radius(tube_radius):
    if tube_radius <= 0.01:
        return True
    return False


@app.callback(
    Output("decrease-sphere-radius-button", "disabled"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
)
def enable_decrease_sphere_radius(tube_radius, sphere_radius):
    if sphere_radius <= tube_radius * 1.25:
        return True
    return False


@app.callback(
    Output("deselect-button", "disabled"),
    Input("selected-vertices", "data"),
    Input("selected-edge", "data"),
)
def enable_deselect_button(selected_vertices, selected_edge):
    if selected_vertices or selected_edge:
        return False
    return True


@app.callback(
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("tooltip", "children", allow_duplicate=True),
    Input("deselect-button", "n_clicks"),
    prevent_initial_call=True,
)
def deselect(n_clicks):
    return None, None, ""


@app.callback(
    Output("select-multiple", "children", allow_duplicate=True),
    Input("select-multiple", "n_clicks"),
    State("select-multiple", "children"),
    prevent_initial_call=True,
)
def toggle_select_multiple(n_clicks, state):
    if state == "Enable select multiple":
        return "Disable select multiple"
    return "Enable select multiple"


@app.callback(
    Output("select-multiple", "children", allow_duplicate=True),
    Input("shift-listener", "n_events"),
    State("shift-listener", "event"),
    prevent_initial_call=True,
)
def toggle_select_multiple(n_events, event):
    if not event:
        return no_update

    event_type = event.get("type")
    if event_type == "keydown":
        return "Disable select multiple"
    return "Enable select multiple"

@app.callback(
    Output("vertex-colors-modal", "is_open", allow_duplicate=True),
    Output("vertex-colors-modal-body", "children"),
    Input("open-vertex-colors-modal", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True
)
def open_modal(n_open, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return True, vertex_color_selector(graph)

@app.callback(
    Output("vertex-colors-modal", "is_open", allow_duplicate=True),
    Input("cancel-vertex-colors-modal", "n_clicks"),
    prevent_initial_call=True
)
def cancel_modal(n_clicks):
    return False

app.clientside_callback(
    ClientsideFunction(namespace="clientside", function_name="change_vertex_colors"),
    Output("vertex-colors-modal", "is_open"),
    Input("close-vertex-colors-modal", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)

if __name__ == "__main__":
    app.run(debug=True)
