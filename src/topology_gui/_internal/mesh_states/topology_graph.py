"""
Topology graph mesh states
=========


Functions to generate mesh states for the topology graph.
"""

from dash_vtk.utils import to_mesh_state

import pyvista as pv
import numpy as np

def build_lines(graph):
    """
    Build base PyVista PolyData object.
    """
    vertex_positions, edges, vertex_colors = graph.get_pyvista_info()
    lines = pv.PolyData(
        vertex_positions,
        lines=edges,
    )
    lines.point_data["colors"] = vertex_colors
    return lines


def tubes_mesh_state(graph, tube_radius):
    """
    Create mesh state for tubes around the edges.
    """
    tubes = build_lines(graph).tube(radius=tube_radius, n_sides=24)
    return to_mesh_state(tubes)


def spheres_mesh_state(graph, sphere_radius):
    """
    Create mesh state for spheres at the vertices.
    """
    spheres = build_lines(graph).glyph(
        geom=pv.Sphere(
            radius=sphere_radius, theta_resolution=24, phi_resolution=24
        ),
        orient=False,
        scale=False,
    )
    return to_mesh_state(spheres, field_to_keep="colors")


def highlight_vertices_mesh_state(centers, sphere_radius):
    """
    Create mesh state for highlight spheres around selected vertices.
    """
    lines = pv.PolyData(
        np.array(centers, dtype=np.float64)
    )
    highlight = lines.glyph( 
        geom=pv.Sphere(
            radius=sphere_radius * 2,
            theta_resolution=24,
            phi_resolution=24,
        ),
        orient=False,
        scale=False,
    )
    return to_mesh_state(highlight)


def highlight_edge_mesh_state(vertex1_position, vertex2_position, tube_radius):
    """
    Create mesh state for highlight tube around selected edge.
    """
    lines = pv.PolyData(
        np.array([vertex1_position, vertex2_position], dtype=np.float64),
        lines=[2, 0, 1],
    )
    highlight = lines.tube(radius=tube_radius * 2, n_sides=24)
    return to_mesh_state(highlight)
