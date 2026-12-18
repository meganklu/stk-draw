import numpy as np

import stk

from settings.atom_colors import get_atom_color
from stk_utils.hydrogens import is_visible
from utils.geometry import offset_direction, parallel_line_spacing


def bond_n_lines(bond_order: int) -> int:
    """
    Number of parallel lines drawn for a bond.
    Double and triple bonds are drawn as 2 and 3 lines; all other bond orders as 1.
    """
    return bond_order if bond_order in (2, 3) else 1


def _extract_mol_info(
    mol: stk.Molecule, color_mode: str = "light", show_hs: bool = True
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Get points, lines, colors, number of lines, and visibility for a molecule.
    Number of lines for a bond depends on the bond order.
    Double and triple bonds are shown as multiple bonds. All other bond orders are displayed as single bonds.

    Returns:
        A tuple of arrays for the atom positions (points), atom indices of the bonds (each vertex pair; lines), colors, bond orders (number of lines), and whether each atom is shown.
    """
    clone = mol.with_canonical_atom_ordering()
    atom_positions = clone.get_position_matrix()

    atom_colors = [
        get_atom_color(atom.get_atomic_number(), color_mode)
        for atom in clone.get_atoms()
    ]

    visible = [is_visible(atom, show_hs) for atom in clone.get_atoms()]

    bonds = []
    n_lines = []
    for bond in clone.get_bonds():
        bonds.append([bond.get_atom1().get_id(), bond.get_atom2().get_id()])
        n_lines.append(bond_n_lines(bond.get_order()))

    return (
        np.array(atom_positions, dtype=np.float64),
        np.array(bonds, dtype=int).reshape(-1, 2),
        np.array(atom_colors, dtype=np.uint8).reshape(-1, 3),
        np.array(n_lines, dtype=int),
        np.array(visible, dtype=bool),
    )


def get_pyvista_atom_info(
    mol: stk.Molecule, color_mode: str = "light", show_hs: bool = True
) -> tuple[np.ndarray, np.ndarray]:
    """
    Get points and colors for a PyVista PolyData object.
    Hydrogens are left out if show_hs is False.

    Returns:
        A tuple of arrays for the atom positions (points) and colors.
    """
    points, _, colors, _, visible = _extract_mol_info(mol, color_mode, show_hs)
    return points[visible], colors[visible]


def get_pyvista_bond_info(
    mol: stk.Molecule,
    sphere_radius: float,
    tube_radius: float,
    color_mode: str = "light",
    show_hs: bool = True,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Get points, lines, and colors for bonds split at their midpoints.
    (Each half is colored by the atom it is attached to.)
    Double and triple bonds are drawn as 2 and 3 parallel lines, respectively, BOND_LINE_SPACING apart.
    Bonds to hydrogens are left out if show_hs is False.

    Returns:
        points: (4 * n_lines, 3) atom1, mid, mid, atom2 for each line
        lines:  (2 * n_lines, 3) rows of [2, i, j] for each half-line
        colors: (4 * n_lines, 3) uint8 RGB per point
    """
    positions, bonds, atom_colors, n_lines, visible = _extract_mol_info(
        mol, color_mode, show_hs
    )

    # Includes hidden hydrogens, so that hiding them doesn't rotate multiple bonds
    neighbors = [[] for _ in range(len(positions))]
    for i, j in bonds:
        neighbors[i].append(j)
        neighbors[j].append(i)

    visible_bonds = visible[bonds].all(axis=1)
    bonds = bonds[visible_bonds]
    n_lines = n_lines[visible_bonds]
    bond_atom1 = bonds[:, 0]
    bond_atom2 = bonds[:, 1]
    n_bonds = len(bonds)

    # Direction for the parallel lines of each multiple bonds ((0,0,0) for single bonds)
    directions = np.zeros((n_bonds, 3))
    for k in np.flatnonzero(n_lines > 1):
        directions[k] = offset_direction(
            positions, neighbors, bond_atom1[k], bond_atom2[k]
        )

    # Map each line back to its bond
    line_bond = np.repeat(
        np.arange(n_bonds), n_lines
    )  # Repeat each index as many times as the n_lines
    first_line = np.cumsum(n_lines) - n_lines  # Start of the bond's line
    index_in_bond = (
        np.arange(len(line_bond)) - first_line[line_bond]
    )  # Number each line within the bond
    # Center the lines on the bond axis
    # 1 line -> 0; 2 lines -> -0.5, +0.5; 3 lines -> -1, 0, +1
    factors = index_in_bond - (n_lines[line_bond] - 1) / 2
    bond_line_spacing = parallel_line_spacing(sphere_radius, tube_radius)
    offsets = factors[:, None] * bond_line_spacing * directions[line_bond]

    # Make array with multiple lines per bond
    atom1 = bond_atom1[line_bond]
    atom2 = bond_atom2[line_bond]
    n = len(line_bond)

    position1 = positions[atom1] + offsets
    position2 = positions[atom2] + offsets
    mid = (position1 + position2) / 2

    # For line k, points are laid out as: 4k = atom1, 4k+1 = mid, 4k+2 = mid, 4k+3 = atom2
    points = np.stack([position1, mid, mid, position2], axis=1).reshape(-1, 3)

    color1 = atom_colors[atom1]
    color2 = atom_colors[atom2]
    colors = (
        np.stack([color1, color1, color2, color2], axis=1)
        .reshape(-1, 3)
        .astype(np.uint8)
    )

    base = 4 * np.arange(n)
    lines = np.empty((2 * n, 3), dtype=int)
    lines[0::2] = np.column_stack(
        [np.full(n, 2), base, base + 1]
    )  # first half
    lines[1::2] = np.column_stack(
        [np.full(n, 2), base + 2, base + 3]
    )  # second half

    return points, lines, colors
