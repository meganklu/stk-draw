"""
Selected sphere and tube mesh states
=========


Functions to generate mesh states for the selected spheres or tubes.
"""

from dash_vtk.utils import to_mesh_state

import pyvista as pv
import numpy as np


def highlight_spheres_mesh_state(centers, sphere_radius):
    """
    Create mesh state for highlight spheres around selected vertices/atoms.
    """
    lines = pv.PolyData(np.array(centers, dtype=np.float64))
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


def highlight_tubes_mesh_state(endpoints, tube_radius):
    """
    Create mesh state for highlight tubes around selected edges/bonds.

    Parameters:
        endpoints:
            The (position1, position2) pair of each selected edge/bond.

        tube_radius:
            The radius of the edge/bond tubes.
    """
    points = np.array(endpoints, dtype=np.float64).reshape(-1, 3)
    lines = pv.PolyData(
        points,
        lines=[
            index
            for i in range(len(endpoints))
            for index in (2, 2 * i, 2 * i + 1)
        ],
    )
    highlight = lines.tube(radius=tube_radius * 2, n_sides=24)
    return to_mesh_state(highlight)
