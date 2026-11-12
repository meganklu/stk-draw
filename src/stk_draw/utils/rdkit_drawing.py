"""
Utilities for RDKit drawing
===========================


This module defines functions for drawing 2D images of molecules with RDKit.
"""

import base64

from rdkit.Chem import AllChem, Draw

from settings.atom_colors import get_rdkit_atom_palette


def draw_png(
    rdkit_mol,
    width,
    height,
    color_mode_switch,
    add_atom_indices=False,
    highlight_atoms=None,
):
    """Draw a 2D image of an RDKit molecule as a base64 PNG data URI.

    The image has a transparent background and uses the atom palette for the
    current color mode (light if color_mode_switch is checked, else dark).
    """
    AllChem.Compute2DCoords(rdkit_mol, clearConfs=True)
    drawer = Draw.MolDraw2DCairo(width, height)
    opts = drawer.drawOptions()
    if not color_mode_switch:
        Draw.SetDarkMode(opts)
    # After SetDarkMode, which replaces the palette
    opts.setAtomPalette(get_rdkit_atom_palette(color_mode_switch))
    opts.clearBackground = False  # transparent background
    opts.addAtomIndices = add_atom_indices  # label with atom ids
    if highlight_atoms:
        # TODO: change highlight atom color/style
        drawer.DrawMolecule(rdkit_mol, highlightAtoms=highlight_atoms)
    else:
        drawer.DrawMolecule(rdkit_mol)
    drawer.FinishDrawing()
    return "data:image/png;base64," + base64.b64encode(drawer.GetDrawingText()).decode()
