"""
Geometry utilities
=========


Shared geometry helpers for drawing multiple lines between two points
(multiple bonds in molecules, multiple connections in topology graphs).
"""

import numpy as np


def offset_direction(
    positions: np.ndarray, neighbors: list[list[int]], index1: int, index2: int
) -> np.ndarray:
    """
    Unit vector perpendicular to the line index1-index2 along which parallel lines are spread.

    Uses a neighboring point so the lines lie in the local plane
    (e.g., the plane of a benzene ring).
    Falls back to an arbitrary perpendicular for linear or isolated fragments (e.g., CO2, N2).

    Parameters:
        positions:
            The (n, 3) array of point positions.

        neighbors:
            The neighbor indices of each point.

        index1, index2:
            The indices of the two points the line connects.
    """
    # Unit vector from index1 to index2
    axis = positions[index2] - positions[index1]
    axis = axis / np.linalg.norm(axis)

    # Check neighbor of each end of the line
    for anchor, other in ((index1, index2), (index2, index1)):
        for neighbor in neighbors[anchor]:
            if neighbor == other:
                continue
            # Vector from anchor (index1 or index2) to neighbor
            v = positions[neighbor] - positions[anchor]
            # Removes part of v along the line (get only the part of v perpendicular to the line)
            perp = v - np.dot(v, axis) * axis
            length = np.linalg.norm(perp)
            # Skip collinear neighbors (checks if neighbor is almost exactly in line with the line)
            if length > 1e-3 * np.linalg.norm(v):
                return perp / length

    # Neither point has a usable neighbor (linear or isolated fragments)
    trial = (
        np.array([1.0, 0.0, 0.0])
        if abs(axis[0]) < 0.9
        else np.array([0.0, 1.0, 0.0])
    )
    perp = np.cross(axis, trial)
    return perp / np.linalg.norm(perp)


def parallel_line_spacing(sphere_radius: float, tube_radius: float) -> float:
    """
    Distance between the parallel lines of a multiple bond/connection.

    Leaves a gap between the tubes and keeps the outer tubes inside the sphere.
    """
    return min(3 * tube_radius, sphere_radius - tube_radius)


def parallel_line_half_width(
    n_lines: int, sphere_radius: float, tube_radius: float
) -> float:
    """
    Distance from the axis of a multiple bond/connection to the axis of its
    outermost parallel line. 0 for a single line.
    """
    return (n_lines - 1) / 2 * parallel_line_spacing(sphere_radius, tube_radius)
