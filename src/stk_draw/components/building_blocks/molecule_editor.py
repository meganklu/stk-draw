"""
Molecule Editor
===============


A Kekule.js molecule editor, run by assets/molecule_editor.js.

The editor ``id`` comes with two stores:

* ``{id}-smiles``: SMILES of the molecules drawn in the editor, updated as
  they are edited
* ``{id}-load``: a molfile to show in the editor ("" to clear it), from
  ``stk_utils.stk_dict.smiles_to_molblock`` (Kekule can't read SMILES
  without its OpenBabel add-on)

Connect them with the clientside functions in the ``molecule_editor``
namespace (see ``callbacks/building_blocks/edit.py``):

* ``load(molfile, id)``: show ``{id}-load`` in the editor
* ``show(*inputs, id)``: create or resize the editor when it may have been
  shown (the inputs only trigger it)
* ``recolor(color_mode, id)``: match the atom colors to the color mode
"""

import json

from dash import dcc, html

from settings.atom_colors import get_atom_color_scheme


def _hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


# Color mode -> atomic number -> "#rrggbb", the same colors as the
# molecule drawings and views
ATOM_COLORS = json.dumps(
    {
        mode: {z: _hex(rgb) for z, rgb in get_atom_color_scheme(mode).items()}
        for mode in ("light", "dark")
    }
)


def molecule_editor(id: str, **kwargs) -> html.Div:
    """Molecule editor ``id`` and its stores. ``kwargs`` go to the editor div
    (e.g., ``style``)."""
    return html.Div(
        [
            html.Div(
                id=id,
                className="molecule-editor",
                **{"data-atom-colors": ATOM_COLORS},
                **kwargs,
            ),
            dcc.Store(id=f"{id}-smiles"),
            dcc.Store(id=f"{id}-load"),
        ]
    )
