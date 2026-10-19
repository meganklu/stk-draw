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


def edges_mesh_state(graph, tube_radius):
    """
    Create mesh state for tubes around the edges.
    """
    edges = build_lines(graph).tube(radius=tube_radius, n_sides=24)
    return to_mesh_state(edges)


def vertices_mesh_state(graph, sphere_radius):
    """
    Create mesh state for spheres at the vertices.
    """
    vertices = build_lines(graph).glyph(
        geom=pv.Sphere(
            radius=sphere_radius, theta_resolution=24, phi_resolution=24
        ),
        orient=False,
        scale=False,
    )
    return to_mesh_state(vertices, field_to_keep="colors")