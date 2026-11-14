"""
Utilities for RDKit drawing
===========================


This module defines functions for drawing 2D images of molecules with RDKit.
"""

import base64

from rdkit.Chem import AllChem, Draw

from settings.atom_colors import get_rdkit_atom_palette

# Mantine's default font stack (--mantine-font-family), so atom labels match
# the rest of the UI.
SYSTEM_FONT_FAMILY = (
    "-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, "
    "sans-serif, Apple Color Emoji, Segoe UI Emoji"
)


def draw_image(
    rdkit_mol,
    width,
    height,
    color_mode,
    add_atom_indices=False,
    highlight_atoms=None,
):
    """Draw a 2D image of an RDKit molecule as a base64 SVG data URI.

    The image has a transparent background and uses the atom palette for the
    current color mode. Labels are drawn as SVG text in the browser's system font
    to match the UI font.
    """
    AllChem.Compute2DCoords(rdkit_mol, clearConfs=True)
    drawer = Draw.MolDraw2DSVG(width, height, -1, -1, True)  # no FreeType
    opts = drawer.drawOptions()
    if color_mode == "dark":
        Draw.SetDarkMode(opts)
    # After SetDarkMode, which replaces the palette
    opts.setAtomPalette(get_rdkit_atom_palette(color_mode))
    opts.clearBackground = False  # transparent background
    opts.addAtomIndices = add_atom_indices  # label with atom ids
    if highlight_atoms:
        opts.fillHighlights = False
        # TODO: change highlight atom color/style
        drawer.DrawMolecule(rdkit_mol, highlightAtoms=highlight_atoms)
    else:
        drawer.DrawMolecule(rdkit_mol)
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText().replace(
        "font-family:sans-serif", f"font-family:{SYSTEM_FONT_FAMILY}"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(
        svg.encode("iso-8859-1")
    ).decode()
