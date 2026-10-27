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
    Patch,
)
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc
from dash_extensions import EventListener

from topology_graph.topology_graph import TopologyGraph
from views.topology_graph import topology_graph_view
from views.stk_molecule import stk_molecule_view
from utils.graph_selection import (
    closest_vertex,
    closest_edge,
)
from stk_utils.stk_dict import mol_to_dict, mol_from_dict
from stk_utils.topology_types import (
    vertex_classes,
    vertex_types,
)
from stk_utils.custom_topology import CustomTopology
from mesh_states.topology_graph import (
    edges_mesh_state,
    vertices_mesh_state,
)
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.selection import (
    highlight_spheres_mesh_state,
    highlight_tube_mesh_state,
)
from mesh_states.empty import EMPTY_MESH_STATE
from menu.interaction_modes import (
    navigate_interaction,
    manipulate_interaction,
)
from menu.name_row import name_row
from menu.menu_row import menu_row
from menu.view_dropdown import vertex_color_selector
from menu.alert import notify
import stk
import stko
import numpy as np
import json
import pathlib
import base64

# from demo_zr_cluster import initial_graph_dict

# GUI setup
app = Dash(__name__, title="stk-draw", external_stylesheets=[dbc.themes.YETI])
server = app.server

# TopologyGraph initialization with Zr cluster
# initial_graph = TopologyGraph.from_dict(initial_graph_dict())
json_file = pathlib.Path(__file__).parent / "3p6_triangle.json"
with json_file.open("r") as f:
    initial_graph = TopologyGraph.from_dict(json.load(f))

initial_tube_radius = 0.05
initial_sphere_radius = 0.1

bb1 = stk.BuildingBlock(
    smiles="[Pd+2]",
    functional_groups=(stk.SingleAtom(stk.Pd(0, charge=2)) for i in range(4)),
    position_matrix=[[0, 0, 0]],
)

bb2 = stk.BuildingBlock(
    smiles="C1=NC=CC(C2=CC=CC(C3=CC=NC=C3)=C2)=C1",
    functional_groups=[
        stk.SmartsFunctionalGroupFactory(
            smarts="[#6]~[#7X2]~[#6]",
            bonders=(1,),
            deleters=(),
        ),
    ],
)

# TODO: remove this initial_cage
initial_cage = stk.ConstructedMolecule(
    topology_graph=stk.cage.M3L6(
        building_blocks=(bb1, bb2),
        # optimizer=stk.MCHammer(),
    ),
)

# App Layout
app.layout = dbc.Container(
    fluid=True,
    style={"height": "100vh"},
    children=[
        dcc.Store(id="graph", data=initial_graph.to_dict()),
        dcc.Store(id="selected-vertices", data=None),
        dcc.Store(id="selected-edge", data=None),
        dcc.Store(id="drag-origin", data=None),
        dcc.Store(
            id="drag-info", data={"dragging": False, "dx": 0, "dy": 0, "dz": 0}
        ),
        dcc.Store(id="tube-radius", data=initial_tube_radius),
        dcc.Store(id="sphere-radius", data=initial_sphere_radius),
        dcc.Store(id="mol", data=mol_to_dict(initial_cage)),
        dcc.Store(
            id="building-blocks", data=[mol_to_dict(bb1), mol_to_dict(bb2)]
        ),
        dcc.Store(id="selected-atoms", data=None),
        dcc.Store(id="selected-bond", data=None),
        dcc.Store(id="optimizer", data=None),
        EventListener(
            id="key-listener",
            events=[
                {"event": "keydown", "props": ["type", "key"]},
                {"event": "keyup", "props": ["type", "key"]},
            ],
        ),
        html.Div(
            [
                name_row(initial_graph),
                menu_row(initial_graph),
            ],
            style={"height": "12%"},
        ),
        html.Div(
            children=[
                dbc.Row(
                    id="view-container",
                    style={"width": "100%", "height": "100%"},
                    children=[
                        dbc.Col(
                            topology_graph_view(
                                initial_graph,
                                initial_tube_radius,
                                initial_sphere_radius,
                            ),
                            width=6,
                        ),
                        dbc.Col(
                            stk_molecule_view(
                                initial_cage,
                                initial_tube_radius * 3,
                                initial_sphere_radius * 3,
                            ),
                            width=6,
                        ),
                    ],
                )
            ],
            style={"height": "88%"},
        ),
        html.Div(
            id="alerts",
            children=[],
            style={
                "position": "fixed",
                "bottom": "25px",
                "left": "25px",
                "zIndex": 1,
                "display": "flex",
                "flexDirection": "column",
                "gap": "8px",
            },
        ),
    ],
)


# Topology Graph Callbacks
@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("topology-graph-view", "clickInfo"),
    State("select-multiple", "children"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edge", "data"),
    State("vertex-type-select", "value"),
    prevent_initial_call=True,
)
def select_graph(
    info,
    select_multiple,
    graph_data,
    selected_vertices,
    selected_edge,
    selected_type,
):
    if not info or "representationId" not in info:
        raise PreventUpdate

    point = np.array(info["worldPosition"])
    graph = TopologyGraph.from_dict(graph_data)
    vertex_ids, vertex_positions, _, _ = graph.get_vertex_info()

    if info["representationId"] in ("vertices-rep", "highlight-vertex-rep"):
        # Select index of the vertex closest to the mouse click position
        vertex_id = int(closest_vertex(point, vertex_ids, vertex_positions))
        vertex = graph.get_vertex(vertex_id)
        x, y, z = vertex.position
        if selected_vertices is None:
            return (
                no_update,
                [vertex_id],
                None,
                notify(
                    f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    "info",
                ),
                vertex.type,
            )
        if vertex_id in selected_vertices:
            # Deselect
            selected_vertices.remove(vertex_id)
            return (no_update, selected_vertices or None, None, no_update, "")

        if select_multiple == "Disable select multiple":
            selected_vertices.append(vertex_id)
            if selected_type == vertex.type:
                type = selected_type
            else:
                type = ""
            return (
                no_update,
                selected_vertices,
                None,
                notify(
                    f"Vertex {vertex_id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    "info",
                ),
                type,
            )

        # Create new edge
        graph.add_edge(selected_vertices[0], vertex_id)
        id_map = graph.canonical_id_map()
        mapped_selected = [id_map[selected_vertices[0]], id_map[vertex_id]]
        return (
            graph.to_dict(),
            None,
            mapped_selected,
            notify(
                f"Vertex {mapped_selected[1]}: ({x:.2f}, {y:.2f}, {z:.2f})\nAdded a new edge between vertex {mapped_selected[0]} and vertex {mapped_selected[1]}",
                "success",
            ),
            "",
        )

    if info["representationId"] in ("edges-rep", "highlight-edge-rep"):
        edge_vertex_ids, _ = graph.get_edge_info()
        (vertex1_id, vertex2_id) = closest_edge(
            point, vertex_ids, vertex_positions, edge_vertex_ids
        )
        if selected_edge == [vertex1_id, vertex2_id]:
            # Deselect
            return no_update, None, None, no_update, ""
        num_connections = graph.get_edge(
            vertex1_id, vertex2_id
        ).num_connections
        return (
            no_update,
            None,
            [vertex1_id, vertex2_id],
            notify(
                f"Edge between vertex {vertex1_id} and vertex {vertex2_id} with {num_connections} connection(s)",
                "info",
            ),
            "",
        )

    raise PreventUpdate


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("delete-button", "n_clicks"),
    Input("key-listener", "n_events"),
    State("key-listener", "event"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    State("selected-edge", "data"),
    State("name-input", "readonly"),
    prevent_initial_call=True,
)
def delete(
    n_clicks,
    n_events,
    event,
    graph_data,
    selected_vertices,
    selected_edge,
    name_input,
):
    if n_clicks or (event.get("key") == "Backspace" and name_input):
        graph = TopologyGraph.from_dict(graph_data)
        if selected_vertices:
            for id in selected_vertices:
                graph.remove_vertex(id)
            return (
                graph.to_dict(),
                None,
                no_update,
                notify(f"Removed vertices {selected_vertices}", "success"),
                "",
            )
        if selected_edge:
            graph.remove_edge(selected_edge[0], selected_edge[1])
            return (
                graph.to_dict(),
                no_update,
                None,
                notify(
                    f"Removed one connection of the edge between vertex {selected_edge[0]} and vertex {selected_edge[1]}",
                    "success",
                ),
                "",
            )
    raise PreventUpdate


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
    Output("alerts", "children", allow_duplicate=True),
    Input("add-vertex-button", "n_clicks"),
    State("vertex-type-select", "value"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def add_vertex(n_clicks, vertex_type, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    next_position = (n_clicks - 1) * 0.05
    vertex = graph.add_vertex(
        [next_position, next_position, next_position], vertex_type
    )
    x, y, z = vertex.position
    return (
        graph.to_dict(),
        [vertex.id],
        notify(
            f"Added vertex {vertex.id}: {vertex.type} at ({x:.2f}, {y:.2f}, {z:.2f})",
            "success",
        ),
    )


@app.callback(
    Output("edges-mesh", "state"),
    Output("vertices-mesh", "state"),
    Input("graph", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
)
def render_graph(graph_data, tube_radius, sphere_radius):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        edges_mesh_state(graph, tube_radius),
        vertices_mesh_state(graph, sphere_radius),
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
    return highlight_spheres_mesh_state(positions, sphere_radius), {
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
        highlight_tube_mesh_state(
            graph.get_vertex(selected_edge[0]).position,
            graph.get_vertex(selected_edge[1]).position,
            tube_radius,
        ),
        {"visibility": True},
    )


@app.callback(
    Output("topology-graph-view", "interactorSettings"),
    Input("interaction-mode-radios", "value"),
)
def update_interaction_mode(mode):
    if mode == 1:
        return navigate_interaction
    return manipulate_interaction


app.clientside_callback(
    ClientsideFunction(namespace="drag", function_name="set_drag_info"),
    Output("topology-graph-view", "id"),
    Input("topology-graph-view", "id"),
    Input("interaction-mode-radios", "value"),
    prevent_initial_call=True,
)


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("drag-origin", "data"),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Input("drag-info", "data"),
    State("drag-origin", "data"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    prevent_initial_call=True,
)
def move_vertex(drag, origin, graph_data, selected_vertices):
    if selected_vertices is None or drag.get("dragId") is None:
        raise PreventUpdate

    graph = TopologyGraph.from_dict(graph_data)

    if origin is None or origin["dragId"] != drag["dragId"]:
        # Record where the vertices started after first message of a new drag
        origin = {
            "dragId": drag["dragId"],
            "positions": {
                str(vertex_id): list(
                    map(float, graph.get_vertex(vertex_id).position)
                )
                for vertex_id in selected_vertices
            },
        }

    total = np.array([drag["dx"], drag["dy"], drag["dz"]], dtype=float)
    message = []
    # Moving vertices doesn't change the canonical order, so vertices[i] has id i
    graph_patch = Patch()

    for vertex_id, start in origin["positions"].items():
        vertex = graph.get_vertex(int(vertex_id))
        if vertex is None:
            continue
        position = (np.asarray(start) + total).tolist()
        graph_patch["vertices"][int(vertex_id)]["position"] = position
        x, y, z = position
        message.append(
            f"Moved vertex {vertex_id} to ({x:.2f}, {y:.2f}, {z:.2f})"
        )

    if drag["dragging"]:
        # Only notify once the drag ends
        return (graph_patch, origin, no_update, no_update, no_update)
    return (
        graph_patch,
        origin,
        None,
        notify("\n".join(message), "success"),
        "",
    )


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("name-input", "readonly"),
    Output("alerts", "children", allow_duplicate=True),
    Input("name-button", "n_clicks"),
    Input("name-input", "n_submit"),
    State("name-input", "readonly"),
    State("name-input", "value"),
    prevent_initial_call=True,
)
def edit_name(button_n_clicks, input_n_submit, input_readonly, name):
    if input_readonly:
        # Clicking button turns on input
        return no_update, False, no_update
    # Change graph name
    graph_patch = Patch()
    graph_patch["name"] = name
    return (
        graph_patch,
        True,
        notify(f"Changed topology graph name to {name}", "success"),
    )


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
    Output("name-input", "value", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("type-select", "value", allow_duplicate=True),
    Output("vertex-type-select", "options", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Output("upload-file", "contents"),
    Input("upload-file", "contents"),
    State("upload-file", "filename"),
    prevent_initial_call=True,
)
def open_from_file(contents, filename):
    if not contents:
        raise PreventUpdate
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
            notify(f"Opened topology graph from file {filename}", "success"),
            graph.type,
            vertex_types(graph.type),
            "",
            None,
        )
    except Exception:
        return (
            no_update,
            no_update,
            no_update,
            no_update,
            notify(f"Unable to open file {filename}", "danger"),
            no_update,
            no_update,
            no_update,
            None,
        )


@app.callback(
    Output("download-file", "data"),
    Output("alerts", "children", allow_duplicate=True),
    Input("save-button", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def save_to_file(n_clicks, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return (
        dict(
            content=json.dumps(graph_data, indent=4),
            filename=f"{graph.name}_graph.json",
        ),
        notify(
            f"Saved topology graph to file {graph.name}_graph.json", "success"
        ),
    )

@app.callback(
    Output("topology-graph-view", "triggerResetCamera"),
    Input("reset-graph-camera-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_graph_camera(n_clicks):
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
    Input("selected-atoms", "data"),
    Input("selected-bond", "data"),
)
def enable_deselect_button(
    selected_vertices, selected_edge, selected_atoms, selected_bond
):
    if selected_vertices or selected_edge or selected_atoms or selected_bond:
        return False
    return True


@app.callback(
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("selected-atoms", "data", allow_duplicate=True),
    Output("selected-bond", "data", allow_duplicate=True),
    Input("deselect-button", "n_clicks"),
    prevent_initial_call=True,
)
def deselect(n_clicks):
    return None, None, None, None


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
    Input("key-listener", "n_events"),
    State("key-listener", "event"),
    prevent_initial_call=True,
)
def toggle_select_multiple_shift(n_events, event):
    if not event or event.get("key") != "Shift":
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
    prevent_initial_call=True,
)
def open_color_modal(n_open, graph_data):
    graph = TopologyGraph.from_dict(graph_data)
    return True, vertex_color_selector(graph)


@app.callback(
    Output("vertex-colors-modal", "is_open", allow_duplicate=True),
    Input("cancel-vertex-colors-modal", "n_clicks"),
    prevent_initial_call=True,
)
def cancel_color_modal(n_clicks):
    return False


app.clientside_callback(
    ClientsideFunction(namespace="alert", function_name="schedule_close"),
    Output("alerts", "id"),
    Input("alerts", "children"),
    prevent_initial_call=True,
)

app.clientside_callback(
    ClientsideFunction(
        namespace="color", function_name="change_vertex_colors"
    ),
    Output("vertex-colors-modal", "is_open"),
    Input("close-vertex-colors-modal", "n_clicks"),
    State("graph", "data"),
    prevent_initial_call=True,
)


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("vertex-type-select", "options"),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("type-select", "value"),
    prevent_initial_call=True,
)
def change_type(type):
    if not type:
        raise PreventUpdate
    graph_patch = Patch()
    graph_patch["type"] = type
    return (
        graph_patch,
        vertex_types(type),
        "",
        notify(f"Graph type changed to {type}", "success"),
    )


@app.callback(
    Output("add-vertex-button", "disabled"),
    Input("vertex-type-select", "value"),
)
def enable_add_vertex_button(vertex_type):
    if vertex_type == "":
        return True
    return False


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("vertex-type-select", "value"),
    State("graph", "data"),
    State("selected-vertices", "data"),
    prevent_initial_call=True,
)
def change_vertex_type(vertex_type, graph_data, selected_vertices):
    if selected_vertices is None or not vertex_type:
        raise PreventUpdate
    graph = TopologyGraph.from_dict(graph_data)
    changes = []
    for id in selected_vertices:
        vertex = graph.get_vertex(id)
        if vertex.type != vertex_type:
            changes.append((id, vertex.type))
            vertex.type = vertex_type
    if not changes:
        raise PreventUpdate
    id_map = graph.canonical_id_map()
    mapped_selected = [id_map[old_id] for old_id in selected_vertices]
    message = "\n".join(
        f"Vertex {id_map[id]}: {old_type} → {vertex_type}"
        for id, old_type in changes
    )
    return graph.to_dict(), mapped_selected, notify(message, "success")


@app.callback(
    Output("graph", "data", allow_duplicate=True),
    Output("name-input", "value", allow_duplicate=True),
    Output("selected-vertices", "data", allow_duplicate=True),
    Output("selected-edge", "data", allow_duplicate=True),
    Output("type-select", "value", allow_duplicate=True),
    Output("vertex-type-select", "options", allow_duplicate=True),
    Output("vertex-type-select", "value", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("new-button", "n_clicks"),
    prevent_initial_call=True,
)
def new_graph(n_clicks):
    graph = TopologyGraph("")
    return (
        graph.to_dict(),
        graph.name,
        None,
        None,
        "",
        None,
        "",
        notify("New topology graph created", "success"),
    )


@app.callback(
    Output("save-button", "disabled"),
    Output("graph-to-png-button", "disabled"),
    Input("graph", "data"),
)
def enable_export_graph(graph_data):
    if graph_data["type"] and graph_data["vertices"]:
        return False, False
    return True, True


app.clientside_callback(
    ClientsideFunction(namespace="export", function_name="export_graphics"),
    Output("graph-to-png-button", "id"),
    Input("graph-to-png-button", "n_clicks"),
    State("topology-graph-view", "id"),
    State("graph", "data"),
    prevent_initial_call=True,
)


# stk Molecule Callbacks
@app.callback(
    Output("mol", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Output("optimizer", "data", allow_duplicate=True),
    Input("graph", "data"),
    Input("building-blocks", "data"),
    Input("optimizer", "data"),
    State("drag-info", "data"),
    prevent_initial_call=True,
)
def graph_to_mol(graph_data, bb_data, optimizer, drag):
    if drag and drag["dragging"]:
        raise PreventUpdate  # only rebuild after vertex dragging is complete

    building_blocks = [mol_from_dict(bb) for bb in bb_data]

    if not graph_data["type"]:
        return (
            None,
            notify("Select a topology graph type", "danger"),
            no_update,
        )
    if not graph_data["vertices"]:
        return None, notify("Add vertices to the graph", "warning"), no_update
    vertex_mapping = vertex_classes(graph_data["type"])
    try:
        vertex_prototypes = [
            vertex_mapping[k["type"]](
                id=k["id"],
                position=k["position"],
                use_neighbor_placement=False,
                aligner_edge=0,
            )
            for k in graph_data["vertices"]
        ]
    except KeyError:
        return (
            None,
            notify(
                f"Change vertex types for graph type {graph_data['type']}",
                "danger",
            ),
            no_update,
        )
    id_mapping: dict[int, stk.Vertex] = {
        i.get_id(): i for i in vertex_prototypes
    }

    edge_prototypes = []
    for edge in graph_data["edges"]:
        for _ in range(edge["num_connections"]):
            edge_prototypes.append(
                stk.Edge(
                    id=len(edge_prototypes),
                    vertex1=id_mapping[edge["vertex1_id"]],
                    vertex2=id_mapping[edge["vertex2_id"]],
                    periodicity=(0, 0, 0),
                    position=None,
                )
            )

    stk_optimizer = stk.NullOptimizer()
    alert = no_update
    if optimizer == "collapser":
        stk_optimizer = stk.Collapser()
        alert = notify("Molecule optimized with Collapser", "success")
    elif optimizer == "mchammer":
        stk_optimizer = stk.MCHammer()
        alert = notify("Molecule optimized with MCHammer", "success")

    try:
        mol = stk.ConstructedMolecule(
            topology_graph=CustomTopology(
                topology_type="cage",
                building_blocks=building_blocks,
                vertex_prototypes=vertex_prototypes,
                edge_prototypes=edge_prototypes,
                # vertex_alignments=vertex_alignments,
                # vertex_positions=vertex_positions,
                reaction_factory=stk.DativeReactionFactory(
                    stk.GenericReactionFactory(
                        bond_orders={
                            frozenset(
                                {
                                    stk.GenericFunctionalGroup,
                                    stk.SingleAtom,
                                }
                            ): 9,
                        },
                    ),
                ),
                # num_processes: int = 1,
                # optimizer: stk.Optimizer = stk.NullOptimizer(),  # noqa: B008
                # scale_multiplier: float = 1.0,
                optimizer=stk_optimizer,
            ),
        )
    except Exception as e:
        return (
            None,
            notify(
                f"Unable to build stk molecule: {type(e).__name__}: {e}",
                "danger",
            ),
            no_update,
        )

    return mol_to_dict(mol), alert, None


@app.callback(
    Output("selected-atoms", "data", allow_duplicate=True),
    Output("selected-bond", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("stk-molecule-view", "clickInfo"),
    State("select-multiple", "children"),
    State("mol", "data"),
    State("selected-atoms", "data"),
    State("selected-bond", "data"),
    prevent_initial_call=True,
)
def select_mol(info, select_multiple, mol_data, selected_atoms, selected_bond):
    if not info or "representationId" not in info:
        raise PreventUpdate

    point = np.array(info["worldPosition"])
    mol = mol_from_dict(mol_data)
    atoms = {atom.get_id(): atom for atom in mol.get_atoms()}
    atom_ids = np.array(list(atoms.keys()))
    atom_positions = mol.get_position_matrix()

    if info["representationId"] in ("atoms-rep", "highlight-atom-rep"):
        # Select index of the atom closest to the mouse click position
        atom_id = int(closest_vertex(point, atom_ids, atom_positions))
        atom = atoms[atom_id]
        x, y, z = atom_positions[atom_id]
        if selected_atoms is not None and atom_id in selected_atoms:
            # Deselect
            selected_atoms.remove(atom_id)
            return selected_atoms or None, None, no_update
        if (
            selected_atoms is None
            or select_multiple == "Enable select multiple"
        ):
            return (
                [atom_id],
                None,
                notify(
                    f"Atom {atom_id}: {atom.__class__.__name__} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    "info",
                ),
            )
        if select_multiple == "Disable select multiple":
            selected_atoms.append(atom_id)
            return (
                selected_atoms,
                None,
                notify(
                    f"Atom {atom_id}: {atom.__class__.__name__} at ({x:.2f}, {y:.2f}, {z:.2f})",
                    "info",
                ),
            )

    if info["representationId"] in ("bonds-rep", "highlight-bond-rep"):
        bonds = {}
        for bond in mol.get_bonds():
            atom1 = bond.get_atom1().get_id()
            atom2 = bond.get_atom2().get_id()
            bonds[(atom1, atom2)] = bond
        bond_atom_ids = np.array(list(bonds.keys()))

        (atom1_id, atom2_id) = closest_edge(
            point, atom_ids, atom_positions, bond_atom_ids
        )
        atom1_id, atom2_id = int(atom1_id), int(atom2_id)
        if selected_bond == [atom1_id, atom2_id] or selected_bond == [
            atom2_id,
            atom1_id,
        ]:
            # Deselect
            return None, None, no_update
        bond = bonds.get((atom1_id, atom2_id)) or bonds.get(
            (atom2_id, atom1_id)
        )
        element1 = atoms[atom1_id].__class__.__name__
        element2 = atoms[atom2_id].__class__.__name__
        order = bond.get_order() if bond is not None else "?"
        return (
            None,
            [atom1_id, atom2_id],
            notify(
                f"Edge between atoms {atom1_id} ({element1}) and vertex {atom2_id} ({element2}) with order {order}",
                "info",
            ),
        )

    raise PreventUpdate


@app.callback(
    Output("bonds-mesh", "state"),
    Output("atoms-mesh", "state"),
    Input("mol", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
)
def render_mol(mol_data, tube_radius, sphere_radius):
    if mol_data:
        mol = mol_from_dict(mol_data)
        return (
            bonds_mesh_state(mol, sphere_radius * 3, tube_radius * 3),
            atoms_mesh_state(mol, sphere_radius * 3),
        )
    return EMPTY_MESH_STATE, EMPTY_MESH_STATE


@app.callback(
    Output("highlight-atom-mesh", "state"),
    Output("highlight-atom-rep", "actor"),
    Input("selected-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("mol", "data"),
)
def render_selected_atoms(selected_atoms, sphere_radius, mol_data):
    if selected_atoms is None or mol_data is None:
        return no_update, {"visibility": False}
    mol = mol_from_dict(mol_data)
    all_positions = mol.get_position_matrix()
    positions = []
    for id in selected_atoms:
        positions.append(all_positions[id])
    return highlight_spheres_mesh_state(positions, sphere_radius * 3), {
        "visibility": True
    }


@app.callback(
    Output("highlight-bond-mesh", "state"),
    Output("highlight-bond-rep", "actor"),
    Input("selected-bond", "data"),
    Input("tube-radius", "data"),
    Input("mol", "data"),
)
def render_selected_bonds(selected_bond, tube_radius, mol_data):
    if selected_bond is None or mol_data is None:
        return no_update, {"visibility": False}
    mol = mol_from_dict(mol_data)
    positions = mol.get_position_matrix()
    return (
        highlight_tube_mesh_state(
            positions[selected_bond[0]],
            positions[selected_bond[1]],
            tube_radius * 3,
        ),
        {"visibility": True},
    )


@app.callback(Output("optimize-dropdown", "disabled"), Input("mol", "data"))
def enable_optimize(mol_data):
    if mol_data:
        return False
    return True


@app.callback(
    Output("optimizer", "data", allow_duplicate=True),
    Input("collapser-button", "n_clicks"),
    prevent_initial_call=True,
)
def set_optimizer_collapser(n_clicks):
    return "collapser"


@app.callback(
    Output("optimizer", "data", allow_duplicate=True),
    Input("mchammer-button", "n_clicks"),
    prevent_initial_call=True,
)
def set_optimizer_mchammer(n_clicks):
    return "mchammer"


@app.callback(
    Output("mol", "data", allow_duplicate=True),
    Output("alerts", "children", allow_duplicate=True),
    Input("gfnff-button", "n_clicks"),
    State("mol", "data"),
    prevent_initial_call=True,
)
def gfnff_optimization(n_clicks, mol_data):
    mol = mol_from_dict(mol_data)
    gfnff = stko.OptimizerSequence(
        stko.GFNFFTopo(
            version="harmonic2020",
            charge=6,  # TODO: check optimization parameters
            solvent="dmso",
            square_planar=True,
        ),
        stko.GFNFFTopo(
            version="conformer2020",
            charge=6,
            solvent="dmso",
            square_planar=True,
        ),
    )
    mol_optimized = gfnff.optimize(mol)
    if mol_optimized:
        return mol_to_dict(mol_optimized), notify(
            "Molecule optimized with GFN-FF", "success"
        )


@app.callback(
    Output("to-mol-button", "disabled"),
    Output("to-xyz-button", "disabled"),
    Output("to-pdb-button", "disabled"),
    Output("mol-to-png-button", "disabled"),
    Input("mol", "data"),
)
def enable_export_mol(mol_data):
    if mol_data:
        return False, False, False, False
    return True, True, True, True


@app.callback(
    Output("download-mol", "data", allow_duplicate=True),
    Input("to-mol-button", "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_mol(n_clicks, mol_data, graph_data):
    mol = mol_from_dict(mol_data)
    writer = stk.MolWriter()
    return dict(
        content=writer.to_string(mol),
        filename=f"{graph_data['name']}_molecule.mol",
    )


@app.callback(
    Output("download-mol", "data", allow_duplicate=True),
    Input("to-xyz-button", "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_xyz(n_clicks, mol_data, graph_data):
    mol = mol_from_dict(mol_data)
    writer = stk.XyzWriter()
    return dict(
        content=writer.to_string(mol),
        filename=f"{graph_data['name']}_molecule.xyz",
    )


@app.callback(
    Output("download-mol", "data", allow_duplicate=True),
    Input("to-pdb-button", "n_clicks"),
    State("mol", "data"),
    State("graph", "data"),
    prevent_initial_call=True,
)
def export_pdb(n_clicks, mol_data, graph_data):
    mol = mol_from_dict(mol_data)
    writer = stk.PdbWriter()
    return dict(
        content=writer.to_string(mol),
        filename=f"{graph_data['name']}_molecule.pdb",
    )

@app.callback(
    Output("alerts", "children", allow_duplicate=True),
    Input("download-mol", "data"),
    prevent_initial_call=True,
)
def export_mol_message(export_data):
    return notify(
        f"Exported stk molecule to file {export_data["filename"]}",
        "success",
    )

app.clientside_callback(
    ClientsideFunction(namespace="export", function_name="export_graphics"),
    Output("mol-to-png-button", "id"),
    Input("mol-to-png-button", "n_clicks"),
    State("stk-molecule-view", "id"),
    State("graph", "data"),
    prevent_initial_call=True,
)

@app.callback(
    Output("alerts", "children", allow_duplicate=True),
    Input("download-graphics", "data"),
    prevent_initial_call=True,
)
def export_graphics_message(export_data):
    if "_molecule.png" in export_data["filename"]:
        return notify(
            f"Exported stk molecule to file {export_data["filename"]}",
            "success",
        )
    return notify(
        f"Exported topology graph to file {export_data["filename"]}",
        "success",
    )

@app.callback(
    Output("stk-molecule-view", "triggerResetCamera"),
    Input("reset-mol-camera-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_mol_camera(n_clicks):
    return n_clicks

@app.callback(
    Output("reset-graph-camera-button", "n_clicks"),
    Output("reset-mol-camera-button", "n_clicks"),
    Input("reset-cameras-button", "n_clicks"),
    State("reset-graph-camera-button", "n_clicks"),
    State("reset-mol-camera-button", "n_clicks"),
    prevent_initial_call=True,
)
def reset_cameras(cameras_n_clicks, graph_n_clicks, mol_n_clicks):
    return graph_n_clicks + 1, mol_n_clicks + 1

if __name__ == "__main__":
    app.run(debug=True)
