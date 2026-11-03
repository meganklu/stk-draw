"""
Topology graph mesh states
=========


Functions to generate mesh states for the topology graph.
"""

from dash_vtk.utils import to_mesh_state

import pyvista as pv

from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE


def build_lines(graph):
    """
    Build base PyVista PolyData object.
    """
    vertex_positions, edges, vertex_colors = graph.get_pyvista_info()
    lines = pv.PolyData(
        vertex_positions,
        lines=edges,
    )
    if len(vertex_colors) > 0:
        lines.point_data["colors"] = vertex_colors
    return lines


def edges_mesh_state(graph, tube_radius):
    """
    Create mesh state for tubes around the edges.
    """
    lines = build_lines(graph)
    if lines.n_lines == 0:
        return EMPTY_MESH_STATE
    edges = lines.tube(radius=tube_radius, n_sides=24)
    return to_mesh_state(edges)


def vertices_mesh_state(graph, sphere_radius):
    """
    Create mesh state for spheres at the vertices.
    """
    lines = build_lines(graph)
    if lines.n_points == 0:
        return EMPTY_COLORED_MESH_STATE
    vertices = lines.glyph(
        geom=pv.Sphere(
            radius=sphere_radius, theta_resolution=24, phi_resolution=24
        ),
        orient=False,
        scale=False,
    )
    return to_mesh_state(vertices, field_to_keep="colors")
