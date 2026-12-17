"""
Utilities for RDKit drawing
===========================


This module defines functions for drawing 2D images of molecules with RDKit.
"""

import base64
from collections import defaultdict
import numpy as np

from dash_mantine_components import DEFAULT_THEME
from rdkit import Chem
from rdkit.Chem import AllChem, Draw, rdDepictor
from rdkit.Geometry import Point2D, Point3D

from settings.theme import THEME
from settings.atom_colors import get_rdkit_atom_palette, get_rdkit_highlight_color

# The theme's font (--mantine-font-family), so atom labels match the rest of the UI
FONT_FAMILY = THEME.get("fontFamily", DEFAULT_THEME["fontFamily"])


def _atom_highlight_map(highlights, color_mode):
    """
    Atom id -> list of RDKit highlight colors, one per highlight kind the atom
    belongs to (so an atom can have several colors).
    """
    atom_colors = defaultdict(list)
    for kind, atom_ids in highlights.items():
        color = get_rdkit_highlight_color(kind, color_mode)
        for atom_id in atom_ids:
            if color not in atom_colors[int(atom_id)]:
                atom_colors[int(atom_id)].append(color)
    return dict(atom_colors)


# Space kept around the outermost atom centers, in molecule units (a bond is
# about 1.5), wide enough for a 0.45 highlight ring or an atom label
_MARGIN = 0.5
_MIN_HALF_SIZE = 1.0


def _view_directions(n=200):
    """Unit vectors spread evenly over a hemisphere (a Fibonacci lattice),
    starting with the z axis. Opposite directions overlap the same atoms."""
    z = 1 - np.arange(n) / n
    angle = np.arange(n) * np.pi * (3 - np.sqrt(5))
    r = np.sqrt(1 - z**2)
    return np.column_stack([r * np.cos(angle), r * np.sin(angle), z])


def _rotate_to_least_overlap(rdkit_mol, min_gain=1.05):
    """Rotate the molecule's 3D coordinates in place so its atoms and bonds
    overlap as little as possible when projected onto the xy plane.

    Each view direction is scored by the closeness of every pair of projected
    points (atoms and bond midpoints). The original orientation is kept unless
    another view's score is at least min_gain times lower.
    """
    conf = rdkit_mol.GetConformer()
    coords = conf.GetPositions()
    coords = coords - coords.mean(axis=0)
    bonds = [(b.GetBeginAtomIdx(), b.GetEndAtomIdx()) for b in rdkit_mol.GetBonds()]
    if not bonds:
        return
    points = np.vstack([coords, coords[np.array(bonds)].mean(axis=1)])

    first, second = np.triu_indices(len(points), k=1)
    pairs = points[first] - points[second]
    squared = (pairs**2).sum(axis=1)
    directions = _view_directions()
    # A pair's projected squared distance is its squared distance minus the
    # part along the view direction. The 0.1 keeps exact overlaps finite.
    scores = np.array(
        [(1 / (squared - (pairs @ v) ** 2 + 0.1)).sum() for v in directions]
    )

    best = int(np.argmin(scores))
    if best == 0 or scores[0] < min_gain * scores[best]:
        return
    # Right-handed axes with the view direction as z, so this is a rotation
    # and never mirrors the molecule
    z_axis = directions[best]
    x_axis = np.cross([0.0, 1.0, 0.0], z_axis)
    if np.linalg.norm(x_axis) < 1e-6:
        x_axis = np.array([1.0, 0.0, 0.0])
    x_axis /= np.linalg.norm(x_axis)
    axes = np.array([x_axis, np.cross(z_axis, x_axis), z_axis])
    for i, position in enumerate(coords @ axes.T):
        conf.SetAtomPosition(i, Point3D(*map(float, position)))


def _rotate_to_fit(rdkit_mol, width, height, min_gain=1.02):
    """Rotate the molecule's 2D coordinates in place so it draws as large as
    possible on a width x height canvas.

    The drawn size is limited by whichever side of the bounding box hits the
    canvas edge first, so each angle is scored by the scale at which it fits,
    min(width / span_x, height / span_y). Angles 0-179 in 1 degree steps cover
    every distinct bounding box. The original orientation is kept unless a
    rotation makes the molecule at least min_gain times larger, so molecules
    that barely benefit keep RDKit's tidy default layout.
    """
    conf = rdkit_mol.GetConformer()
    coords = conf.GetPositions()[:, :2]
    coords = coords - coords.mean(axis=0)

    angles = np.radians(np.arange(180))
    cos, sin = np.cos(angles), np.sin(angles)
    # Rotated x and y of every atom at every angle, shape (n_angles, n_atoms)
    x = np.outer(cos, coords[:, 0]) - np.outer(sin, coords[:, 1])
    y = np.outer(sin, coords[:, 0]) + np.outer(cos, coords[:, 1])
    # Floor the spans so a single atom or a perfectly straight chain never divides by zero
    span_x = np.maximum(np.ptp(x, axis=1), 1e-6)
    span_y = np.maximum(np.ptp(y, axis=1), 1e-6)
    scale = np.minimum(width / span_x, height / span_y)

    best = int(np.argmax(scale))
    if best == 0 or scale[best] < min_gain * scale[0]:
        return
    # Write the rotation into the conformer rather than using drawOptions().rotate
    for i, (xi, yi) in enumerate(zip(x[best], y[best])):
        pos = conf.GetAtomPosition(i)
        pos.x, pos.y = float(xi), float(yi)
        conf.SetAtomPosition(i, pos)


def draw_image(
    rdkit_mol,
    width,
    height,
    color_mode,
    add_atom_indices=False,
    highlights=None,
    keep_geometry=False,
):
    """Draw a 2D image of an RDKit molecule as a base64 SVG data URI.

    The image has a transparent background and uses the atom palette for the
    current color mode. Labels are drawn as SVG text in the theme's font to match
    the UI.

    highlights maps a highlight kind ("atoms","bonders", "deleters", "placers")
    to the atom ids to highlight in that kind's color. Highlights are unfilled
    ellipses around the atoms, and atoms in several kinds get a ring split into
    one arc per color. Bonds are not highlighted.

    keep_geometry draws the molecule's own 3D coordinates (rotated to the view
    with the least overlap) instead of computing a 2D layout.
    """
    # Remove explicit Hs if not including atom indices
    if not add_atom_indices:
        rdkit_mol = Chem.RemoveHs(rdkit_mol)

    if keep_geometry:
        _rotate_to_least_overlap(rdkit_mol)
    else:
        # Compute 2D molecular coordinates with Schrödinger's CoordGen library (better for alkyne bond angle)
        rdDepictor.SetPreferCoordGen(True)
        AllChem.Compute2DCoords(rdkit_mol, clearConfs=True)

    _rotate_to_fit(rdkit_mol, width, height)

    drawer = Draw.MolDraw2DSVG(width, height, -1, -1, True)  # no FreeType
    opts = drawer.drawOptions()

    # Fix the scale and position of the drawing from the atom positions alone
    # (not everything RDKit draws). The margin leaves room for those rings and labels.
    opts.padding = 0.02
    positions = rdkit_mol.GetConformer().GetPositions()[:, :2]
    center = (positions.min(axis=0) + positions.max(axis=0)) / 2
    # A minimum half-size keeps a single atom from being enlarged to fill the canvas
    half = np.maximum(np.ptp(positions, axis=0) / 2 + _MARGIN, _MIN_HALF_SIZE)
    drawer.SetScale(width, height, Point2D(*(center - half)), Point2D(*(center + half)))

    if color_mode == "dark":
        Draw.SetDarkMode(opts)
    # After SetDarkMode, which replaces the palette
    opts.setAtomPalette(get_rdkit_atom_palette(color_mode))

    opts.clearBackground = False  # transparent background
    opts.addAtomIndices = add_atom_indices  # label with atom ids
    if highlights and any(highlights.values()):
        opts.circleAtoms = True
        opts.fillHighlights = False  # rings
        opts.highlightRadius = 0.45  # larger than the 0.3 default
        drawer.DrawMoleculeWithHighlights(
            rdkit_mol, "", _atom_highlight_map(highlights, color_mode), {}, {}, {}, -1
        )
    else:
        drawer.DrawMolecule(rdkit_mol)
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText().replace(
        "font-family:sans-serif", f"font-family:{FONT_FAMILY}"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(
        svg.encode("iso-8859-1")
    ).decode()
