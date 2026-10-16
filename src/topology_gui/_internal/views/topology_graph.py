import dash_vtk

from topology_gui._internal.topology_graph.topology_graph import TopologyGraph
from topology_gui._internal.mesh_states.topology_graph import (
    topo_tubes_mesh_state,
    topo_spheres_mesh_state,
)
from topology_gui._internal.mesh_states.selection import (
    highlight_vertices_mesh_state,
    highlight_edge_mesh_state,
)
from topology_gui._internal.menu.interaction_modes import (
    navigate_interaction,
    manipulate_interaction,
)

def topology_graph_view(initial_graph, initial_tube_radius, initial_sphere_radius):
    return dash_vtk.View(
        id="topology-graph-view",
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
                        state=topo_tubes_mesh_state(initial_graph, initial_tube_radius),
                    )
                ],
            ),
            dash_vtk.GeometryRepresentation(
                id="spheres-rep",
                mapper={"colorMode": 2},
                children=[
                    dash_vtk.Mesh(
                        id="spheres-mesh",
                        state=topo_spheres_mesh_state(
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
