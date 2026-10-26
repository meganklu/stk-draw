"""
stk Molecule mesh states
=========


Functions to generate mesh states for the stk molecule.
"""

from dash_vtk.utils import to_mesh_state

import pyvista as pv
import numpy as np
import stk

from stk_utils.pyvista_info import get_pyvista_atom_info, get_pyvista_bond_info


def bonds_mesh_state(mol, sphere_radius, tube_radius):
    """
    Create mesh state for tubes around the bonds.
    """
    points, lines, colors = get_pyvista_bond_info(mol, sphere_radius, tube_radius)
    lines = pv.PolyData(
        points,
        lines=lines,
    )
    lines.point_data["colors"] = colors
    tubes = lines.tube(radius=tube_radius, n_sides=24)
    return to_mesh_state(tubes, field_to_keep="colors")


def atoms_mesh_state(mol, sphere_radius):
    """
    Create mesh state for spheres at the atoms.
    """
    atom_positions, atom_colors = get_pyvista_atom_info(mol)
    lines = pv.PolyData(
        atom_positions,
    )
    lines.point_data["colors"] = atom_colors
    spheres = lines.glyph(
        geom=pv.Sphere(
            radius=sphere_radius, theta_resolution=24, phi_resolution=24
        ),
        orient=False,
        scale=False,
    )
    return to_mesh_state(spheres, field_to_keep="colors")
