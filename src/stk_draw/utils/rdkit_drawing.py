"""
Utilities for RDKit drawing
===========================


This module defines functions for drawing 2D images of molecules with RDKit.
"""

import base64
from collections import defaultdict

from dash_mantine_components import DEFAULT_THEME
from rdkit.Chem import AllChem, Draw, rdDepictor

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


def draw_image(
    rdkit_mol,
    width,
    height,
    color_mode,
    add_atom_indices=False,
    highlights=None,
):
    """Draw a 2D image of an RDKit molecule as a base64 SVG data URI.

    The image has a transparent background and uses the atom palette for the
    current color mode. Labels are drawn as SVG text in the theme's font to match
    the UI.

    highlights maps a highlight kind ("atoms","bonders", "deleters", "placers")
    to the atom ids to highlight in that kind's color. Highlights are unfilled
    ellipses around the atoms, and atoms in several kinds get a ring split into
    one arc per color. Bonds are not highlighted.
    """
    rdDepictor.SetPreferCoordGen(True)
    AllChem.Compute2DCoords(rdkit_mol, clearConfs=True)
    drawer = Draw.MolDraw2DSVG(width, height, -1, -1, True)  # no FreeType
    opts = drawer.drawOptions()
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
