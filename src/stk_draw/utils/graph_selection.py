"""
Utilities for graph selection
=========


This module defines functions for selecting the closest objects on a graph.
"""

import numpy as np


def closest_vertex(
    point: tuple[float, float, float] | np.ndarray,
    vertex_ids: np.ndarray,
    vertex_positions: np.ndarray,
) -> int:
    """
    Returns the id of the closest vertex to the point.

    Parameters:
        point:
            The coordinates of the point.

        vertex_ids:
            An array of the vertex ids.

        vertex_positions:
            An array of the vertex positions.

    Returns:
        The id of the closest vertex.
    """
    index = int(
        np.argmin(np.linalg.norm(np.array(vertex_positions) - point, axis=1))
    )
    return vertex_ids[index]


def closest_edge(
    point: tuple[float, float, float] | np.ndarray,
    vertex_ids: np.ndarray,
    vertex_positions: np.ndarray,
    edge_vertex_ids: np.ndarray,
) -> tuple[int, int]:
    """
    Returns the ids of the vertices connected to the edge closest to the point.

    Parameters:
        point:
            The coordinates of the point.

        vertex_ids:
            An array of the vertex ids.

        vertex_positions:
            An array of the vertex positions.

        edge_vertex_ids:
            An array of the vertex id pairs for the edges.

    Returns:
        The ids of the vertices connected to the closest edge.
    """
    point = np.asarray(point, dtype=float)

    # Map vertex ids -> row indices in vertex_positions
    sorter = np.argsort(vertex_ids)  # indices that would sort vertex_ids
    pos = np.searchsorted(
        vertex_ids, edge_vertex_ids, sorter=sorter
    )  # position of each item in edge_vertex_ids in sorted vertex_ids
    pos = np.clip(
        pos, 0, len(vertex_ids) - 1
    )  # prevents IndexError when an edge refers to an id not in vertex_ids
    edge_indices = sorter[pos]  # convert sorted view back to original view
    if not np.array_equal(vertex_ids[edge_indices], edge_vertex_ids):
        raise ValueError(
            "edge_vertex_ids contains ids not present in vertex_ids"
        )

    a = vertex_positions[edge_indices[:, 0]]
    b = vertex_positions[edge_indices[:, 1]]

    # Vectors from starting point (a)
    ap = point - a
    ab = b - a

    # Project onto each segment, clamped to the segment's endpoints so that
    # an edge's infinite extension cannot be closer than the clicked edge
    projection_factor = np.clip(
        np.einsum("ij,ij->i", ap, ab)
        / np.maximum(np.einsum("ij,ij->i", ab, ab), 1e-12),
        0.0,
        1.0,
    )
    projected = a + projection_factor[:, None] * ab
    index = int(np.argmin(np.linalg.norm(projected - point, axis=1)))
    return edge_vertex_ids[index]
