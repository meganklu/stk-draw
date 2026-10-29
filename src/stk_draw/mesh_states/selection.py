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


def highlight_tube_mesh_state(vertex1_position, vertex2_position, tube_radius):
    """
    Create mesh state for highlight tube around selected edge/bond.
    """
    lines = pv.PolyData(
        np.array([vertex1_position, vertex2_position], dtype=np.float64),
        lines=[2, 0, 1],
    )
    highlight = lines.tube(radius=tube_radius * 2, n_sides=24)
    return to_mesh_state(highlight)
