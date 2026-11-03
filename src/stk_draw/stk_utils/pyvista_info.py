import numpy as np

import stk
from rdkit.Chem import Draw

def _rdkit_atom_colors(color_mode_switch: bool) -> dict[int, list[int]]:
    """
    RDKit's atom palette (same colors as the 2D building block images),
    converted from RGBA floats to RGB 0-255.
    RDKit uses the -1 entry for elements not in the palette.
    """
    opts = Draw.MolDrawOptions()
    if not color_mode_switch:
        Draw.SetDarkMode(opts)
    return {
        atomic_number: [round(c * 255) for c in rgba[:3]]
        for atomic_number, rgba in opts.getAtomPalette().items()
    }


LIGHT_ATOM_COLOR_SCHEME = _rdkit_atom_colors(color_mode_switch=True)
DARK_ATOM_COLOR_SCHEME = _rdkit_atom_colors(color_mode_switch=False)


def _extract_mol_info(
    mol: stk.Molecule, color_mode_switch: bool = True
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Get points, lines, colors, and number of lines for a molecule.
    Number of lines for a bond depends on the bond order.
    Double and triple bonds are shown as multiple bonds. All other bond orders are displayed as single bonds.

    Returns:
        A tuple of arrays for the atom positions (points), atom indices of the bonds (each vertex pair; lines), colors, and bond orders (number of lines).
    """
    clone = mol.with_canonical_atom_ordering()
    atom_positions = clone.get_position_matrix()

    color_scheme = (
        LIGHT_ATOM_COLOR_SCHEME if color_mode_switch else DARK_ATOM_COLOR_SCHEME
    )
    atom_colors = []
    for atom in clone.get_atoms():
        atomic_number = atom.get_atomic_number()
        if atomic_number in color_scheme:
            atom_colors.append(color_scheme[atomic_number])
        else:
            atom_colors.append(color_scheme[-1])

    bonds = []
    n_lines = []
    for bond in clone.get_bonds():
        bonds.append([bond.get_atom1().get_id(), bond.get_atom2().get_id()])
        bond_order = bond.get_order()
        if bond_order == 2 or bond_order == 3:
            n_lines.append(bond_order)
        else:
            n_lines.append(1)

    return (
        np.array(atom_positions, dtype=np.float64),
        np.array(bonds, dtype=int).reshape(-1, 2),
        np.array(atom_colors, dtype=np.uint8).reshape(-1, 3),
        np.array(n_lines, dtype=int),
    )


def _offset_direction(
    positions: np.ndarray, neighbors: list[list[int]], atom1: int, atom2: int
) -> np.ndarray:
    """
    Unit vector perpendicular to bond atom1-atom2 along which the parallel lines are spread.

    Uses a neighboring atom so the lines lie in the local molecular plane
    (e.g., the plane of a benzene ring).
    Falls back to an arbitrary perpendicular for linear or isolated fragments (e.g., CO2, N2).
    """
    # Unit vector from atom1 to atom2
    axis = positions[atom2] - positions[atom1]
    axis = axis / np.linalg.norm(axis)

    # Check neighbor of each end of the bond
    for anchor, other in ((atom1, atom2), (atom2, atom1)):
        for neighbor in neighbors[anchor]:
            if neighbor == other:
                continue
            # Vector from anchor (atom1 or atom2) to neighbor
            v = positions[neighbor] - positions[anchor]
            # Removes part of v along the bond (get only the part of v perpindicular to the bond)
            perp = v - np.dot(v, axis) * axis
            length = np.linalg.norm(perp)
            # Skip collinear neighbors (checks if neighbor is almost exactly in line with the bond)
            if length > 1e-3 * np.linalg.norm(v):
                return perp / length

    # Neither atom has a usable neighbor (linear or isolated fragments)
    trial = (
        np.array([1.0, 0.0, 0.0])
        if abs(axis[0]) < 0.9
        else np.array([0.0, 1.0, 0.0])
    )
    perp = np.cross(axis, trial)
    return perp / np.linalg.norm(perp)


def get_pyvista_atom_info(
    mol: stk.Molecule, color_mode_switch: bool = True
) -> tuple[np.ndarray, np.ndarray]:
    """
    Get points and colors for a PyVista PolyData object.

    Returns:
        A tuple of arrays for the atom positions (points) and colors.
    """
    points, _, colors, _ = _extract_mol_info(mol, color_mode_switch)
    return points, colors


def get_pyvista_bond_info(
    mol: stk.Molecule,
    sphere_radius: float,
    tube_radius: float,
    color_mode_switch: bool = True,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Get points, lines, and colors for bonds split at their midpoints.
    (Each half is colored by the atom it is attached to.)
    Double and triple bonds are drawn as 2 and 3 parallel lines, respectively, BOND_LINE_SPACING apart.

    Returns:
        points: (4 * n_lines, 3) atom1, mid, mid, atom2 for each line
        lines:  (2 * n_lines, 3) rows of [2, i, j] for each half-line
        colors: (4 * n_lines, 3) uint8 RGB per point
    """
    positions, bonds, atom_colors, n_lines = _extract_mol_info(
        mol, color_mode_switch
    )
    bond_atom1 = bonds[:, 0]
    bond_atom2 = bonds[:, 1]
    n_bonds = len(bonds)

    # Direction for the parallel lines of each multiple bonds ((0,0,0) for single bonds)
    neighbors = [[] for _ in range(len(positions))]
    for i, j in bonds:
        neighbors[i].append(j)
        neighbors[j].append(i)
    directions = np.zeros((n_bonds, 3))
    for k in np.flatnonzero(n_lines > 1):
        directions[k] = _offset_direction(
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
    # Determine bond line spacing based on sphere and tube radius
    # Conditions: leave a gap beteween the tubes and keep the outer tubes inside the sphere
    bond_line_spacing = min(3 * tube_radius, sphere_radius - tube_radius)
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
