"""
Selected sphere and tube mesh states
=========


Functions to generate mesh states for the selected spheres or tubes.
"""

from dash_vtk.utils import to_mesh_state

import pyvista as pv
import numpy as np

from mesh_states.empty import EMPTY_MESH_STATE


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


def highlight_tubes_mesh_state(endpoints, tube_radius, half_widths=None):
    """
    Create mesh state for highlight tubes around selected edges/bonds.

    Parameters:
        endpoints:
            The (position1, position2) pair of each selected edge/bond.

        tube_radius:
            The radius of the edge/bond tubes.

        half_widths:
            Optional distance from the axis to the outermost parallel line of
            each selected edge/bond (0 for a single line). The highlight is
            widened by this much so it covers every line.
    """
    if len(endpoints) == 0:
        return EMPTY_MESH_STATE
    if half_widths is None:
        half_widths = [0.0] * len(endpoints)

    # One tube per distinct radius (tube() takes a single radius)
    tubes = []
    for half_width in sorted(set(half_widths)):
        group = [
            pair
            for pair, width in zip(endpoints, half_widths, strict=True)
            if width == half_width
        ]
        points = np.array(group, dtype=np.float64).reshape(-1, 3)
        lines = pv.PolyData(
            points,
            lines=[
                index
                for i in range(len(group))
                for index in (2, 2 * i, 2 * i + 1)
            ],
        )
        tubes.append(
            lines.tube(radius=tube_radius * 2 + half_width, n_sides=24)
        )
    highlight = pv.merge(tubes) if len(tubes) > 1 else tubes[0]
    return to_mesh_state(highlight)
