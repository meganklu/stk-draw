"""
Topology graph mesh states
=========


Functions to generate mesh states for the topology graph.
"""

import dash
import dash_vtk
from dash_vtk.utils import to_mesh_state

import pyvista as pv
import numpy as np

# Shape dimension constants
TUBE_RADIUS = 0.05
SPHERE_RADIUS = 0.1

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

def tubes_mesh_state(graph):
    """
    Create mesh state for tubes around the edges.
    """
    tubes = build_lines(graph).tube(radius=TUBE_RADIUS, n_sides=24)
    return to_mesh_state(tubes)

def spheres_mesh_state(graph):
    """
    Create mesh state for spheres at the vertices.
    """
    spheres = build_lines(graph).glyph(
        geom=pv.Sphere(radius=SPHERE_RADIUS, theta_resolution=24, phi_resolution=24),
        orient=False,
        scale=False,
    )
    return to_mesh_state(spheres, field_to_keep="colors")

def highlight_vertex_mesh_state(center):
    """
    Create mesh state for highlight sphere around selected vertex.
    """
    highlight = pv.Sphere(
        radius=SPHERE_RADIUS * 2, 
        center=center,
        theta_resolution=24,
        phi_resolution=24
    )
    return to_mesh_state(highlight)

def highlight_edge_mesh_state(vertex1_position, vertex2_position):
    """
    Create mesh state for highlight tube around selected edge.
    """
    lines = pv.PolyData(
        np.array([vertex1_position, vertex2_position]),
        force_float=False,
        lines=[2, 0, 1],
    )
    highlight = lines.tube(
        radius=TUBE_RADIUS * 2,
        n_sides=24
    )
    return to_mesh_state(highlight)

def add_vertex_mesh_state(center):
    """
    Create mesh state for vertex to be added.
    """
    vertex = pv.Sphere(
        radius=SPHERE_RADIUS, 
        center=center,
        theta_resolution=24,
        phi_resolution=24
    )
    return to_mesh_state(vertex)