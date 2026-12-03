"""
Topology graph mesh states
=========


Functions to generate mesh states for the topology graph.
"""

from dash_vtk.utils import to_mesh_state

import numpy as np
import pyvista as pv

from mesh_states.empty import EMPTY_MESH_STATE, EMPTY_COLORED_MESH_STATE
from utils.geometry import offset_direction, parallel_line_spacing

# Edges with up to this many connections are drawn as that many parallel lines.
# Edges with more are drawn as a single dashed line.
MAX_PARALLEL_LINES = 3

# Dash and gap lengths in multiples of the tube radius
DASH_LENGTH = 3
DASH_GAP = 1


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


def edge_n_lines(num_connections):
    """
    Number of parallel lines drawn for an edge (1 for dashed edges).
    """
    return num_connections if num_connections <= MAX_PARALLEL_LINES else 1


def _dash_segments(start, end, sphere_radius, tube_radius):
    """
    Split the visible part of the line start-end (between the vertex spheres)
    into dashes. Starts and ends with a dash.

    Returns:
        A list of (dash start, dash end) position pairs.
    """
    length = np.linalg.norm(end - start)
    axis = (end - start) / length
    visible_start = start + sphere_radius * axis
    visible_length = length - 2 * sphere_radius

    dash = DASH_LENGTH * tube_radius
    gap = DASH_GAP * tube_radius
    # n dashes and n - 1 gaps must fit in the visible length
    n_dashes = int((visible_length + gap) // (dash + gap))
    if n_dashes < 2:
        # Too short to look dashed: draw the whole line
        return [(start, end)]

    # Stretch the gaps so the dashes fill the visible length exactly
    gap = (visible_length - n_dashes * dash) / (n_dashes - 1)
    segments = []
    for i in range(n_dashes):
        dash_start = visible_start + i * (dash + gap) * axis
        segments.append((dash_start, dash_start + dash * axis))
    return segments


def get_pyvista_edge_info(graph, sphere_radius, tube_radius):
    """
    Get points and lines for the edges of a topology graph.

    Edges with 2 or 3 connections are drawn as that many parallel lines.
    Edges with more than MAX_PARALLEL_LINES connections are drawn as a dashed line.

    Returns:
        points: (2 * n_segments, 3) start and end of each segment
        lines: (n_segments, 3) rows of [2, i, j] for each segment
    """
    positions, edges, _ = graph.get_pyvista_info()
    _, num_connections = graph.get_edge_info()
    pairs = edges[:, 1:]

    # Neighbors keep the parallel lines in the local plane of the graph
    neighbors = [[] for _ in range(len(positions))]
    for i, j in pairs:
        neighbors[i].append(j)
        neighbors[j].append(i)

    spacing = parallel_line_spacing(sphere_radius, tube_radius)

    segments = []
    for (i, j), n in zip(pairs, num_connections, strict=True):
        start, end = positions[i], positions[j]
        if np.linalg.norm(end - start) < 1e-9:
            continue  # Overlapping vertices: nothing to draw
        if n > MAX_PARALLEL_LINES:
            segments.extend(
                _dash_segments(start, end, sphere_radius, tube_radius)
            )
        elif n > 1:
            direction = offset_direction(positions, neighbors, i, j)
            # Center the lines on the edge axis
            # 2 lines -> -0.5, +0.5; 3 lines -> -1, 0, +1
            for k in range(n):
                offset = (k - (n - 1) / 2) * spacing * direction
                segments.append((start + offset, end + offset))
        else:
            segments.append((start, end))

    points = np.array(segments, dtype=np.float64).reshape(-1, 3)
    base = 2 * np.arange(len(segments))
    lines = np.column_stack(
        [np.full(len(segments), 2), base, base + 1]
    ).astype(int)
    return points, lines


def edges_mesh_state(graph, tube_radius, sphere_radius):
    """
    Create mesh state for tubes around the edges.
    """
    points, lines = get_pyvista_edge_info(graph, sphere_radius, tube_radius)
    if len(lines) == 0:
        return EMPTY_MESH_STATE
    lines = pv.PolyData(points, lines=lines)
    # Capped so the ends of the dashes are closed
    edges = lines.tube(radius=tube_radius, n_sides=24, capping=True)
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
