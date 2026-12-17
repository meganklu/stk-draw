"""
stk Molecule mesh states
=========


Functions to generate mesh states for the stk molecule.
"""

from dash_vtk.utils import to_mesh_state

import pyvista as pv

from stk_utils.pyvista_info import get_pyvista_atom_info, get_pyvista_bond_info
from settings.config import THETA_RESOLUTION, PHI_RESOLUTION, N_SIDES
from mesh_states.empty import EMPTY_COLORED_MESH_STATE

def bonds_mesh_state(mol, sphere_radius, tube_radius, color_mode="light", show_hs=True):
    """
    Create mesh state for tubes around the bonds.
    """
    points, lines, colors = get_pyvista_bond_info(
        mol, sphere_radius, tube_radius, color_mode, show_hs
    )
    lines = pv.PolyData(
        points,
        lines=lines,
    )
    if lines.n_lines == 0:
        return EMPTY_COLORED_MESH_STATE
    lines.point_data["colors"] = colors
    tubes = lines.tube(radius=tube_radius, n_sides=N_SIDES)
    return to_mesh_state(tubes, field_to_keep="colors")


def atoms_mesh_state(mol, sphere_radius, color_mode="light", show_hs=True):
    """
    Create mesh state for spheres at the atoms.
    """
    atom_positions, atom_colors = get_pyvista_atom_info(mol, color_mode, show_hs)
    lines = pv.PolyData(
        atom_positions,
    )
    if lines.n_points == 0:
        return EMPTY_COLORED_MESH_STATE
    lines.point_data["colors"] = atom_colors
    spheres = lines.glyph(
        geom=pv.Sphere(
            radius=sphere_radius, theta_resolution=THETA_RESOLUTION, phi_resolution=PHI_RESOLUTION
        ),
        orient=False,
        scale=False,
    )
    return to_mesh_state(spheres, field_to_keep="colors")
