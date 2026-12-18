"""
Functional Group Factory Callbacks
==================================


Callbacks for the modal that adds functional group factories.
"""

from dash import (
    callback,
    Input,
    Output,
    State,
    no_update,
)
import stk
from rdkit import Chem
from stk_utils.stk_dict import mol_from_dict, mol_to_dict
from stk_utils.atom_labels import smarts_atom_options
from stk_utils.functional_group_factories import (
    get_fg_factory_defaults,
    get_fg_factory_string,
    get_fg_factory_type,
)
from utils.rdkit_drawing import draw_image

from callbacks.building_blocks.functional_groups import save_new_fgs


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Input("fg-factory-modal-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_fg_factory_modal(n_clicks):
    return "fg-factory-modal"


@callback(
    Output("bb-modal-stack", "open", allow_duplicate=True),
    Output("fg-factory-select", "value", allow_duplicate=True),
    Input("fg-smarts-factory-modal-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_smarts_fg_factory_modal(n_clicks):
    return "fg-factory-modal", "SMARTS functional group factory"


@callback(
    Output("fg-string-input", "readOnly"),
    Output("fg-string-input", "required"),
    Input("fg-factory-select", "value"),
)
def enable_fg_string_edit(fg_factory):
    if fg_factory == "SMARTS functional group factory":
        return False, True
    return True, False


@callback(
    Output("fg-string-row", "style"),
    Output("bonders-row", "style"),
    Output("deleters-row", "style"),
    Output("placers-row", "style"),
    Input("fg-factory-select", "value"),
)
def show_factory_options(fg_factory):
    if fg_factory == "Ring amine factory":
        return (
            {},
            {"display": "none"},
            {"display": "none"},
            {"display": "none"},
        )
    elif fg_factory:
        return {}, {}, {}, {}
    return (
        {"display": "none"},
        {"display": "none"},
        {"display": "none"},
        {"display": "none"},
    )


@callback(
    Output("fg-string-input", "value"),
    Input("fg-factory-select", "value"),
)
def set_factory_string(fg_factory):
    return get_fg_factory_string(fg_factory)


@callback(
    Output("bonders-select", "value"),
    Output("deleters-select", "value"),
    Output("placers-select", "value"),
    Input("bonders-select", "data"),
    Input("deleters-select", "data"),
    Input("placers-select", "data"),
    Input("fg-factory-select", "value"),
)
def set_factory_defaults(bonders_options, deleters_options, placers_options, fg_factory):
    # dmc.MultiSelect values are lists of strings
    return [[str(i) for i in atoms or []] for atoms in get_fg_factory_defaults(fg_factory)]


@callback(
    Output("bonders-select", "data"),
    Output("deleters-select", "data"),
    Output("placers-select", "data"),
    Input("fg-string-input", "value"),
)
def set_factory_atom_options(fg_string):
    options = smarts_atom_options(fg_string)
    return options, options, options


@callback(
    Output("fg-factory-image", "src"),
    Output("fg-factory-image", "alt"),
    Input("fg-string-input", "value"),
    Input("color-mode-toggle", "computedColorScheme"),
    Input("bonders-select", "value"),
    Input("deleters-select", "value"),
    Input("placers-select", "value"),
    Input("bonders-highlight-switch", "checked"),
    Input("deleters-highlight-switch", "checked"),
    Input("placers-highlight-switch", "checked"),
    Input("fg-factory-select", "value"),
)
def draw_smarts(
    fg_string,
    color_mode,
    bonders,
    deleters,
    placers,
    highlight_bonders,
    highlight_deleters,
    highlight_placers,
    fg_factory,
):
    if fg_string:
        fg_rdkit = Chem.MolFromSmarts(fg_string)
        if fg_rdkit:
            highlights = None
            # The ring amine factory has no bonder, deleter or placer selects
            if fg_factory != "Ring amine factory":
                highlights = {
                    key: [int(i) for i in value or []]
                    for key, value, checked in (
                        ("bonders", bonders, highlight_bonders),
                        ("deleters", deleters, highlight_deleters),
                        ("placers", placers, highlight_placers),
                    )
                    if checked
                }
            src = draw_image(
                fg_rdkit,
                300,
                300,
                color_mode,
                add_atom_indices=True,
                highlights=highlights,
            )
            return src, "Drawing of the functional group with atom numbers"
    return None, ""


@callback(
     Output("fg-factory-image-card", "data-status"),
     Input("fg-factory-image", "src"),
)
def set_fg_factory_card_color(src):
    if src:
        return "primary"
    return "danger"


@callback(
    Output("fg-factory-add-button", "disabled"),
    Output("fg-factory-add-tooltip", "label"),
    Input("fg-factory-select", "value"),
    Input("fg-string-input", "value"),
    Input("bonders-select", "value"),
)
def enable_add_fg_button(fg_factory, fg_string, bonders):
    if fg_factory == "Ring amine factory":
        return False, no_update
    if fg_string and bonders:
        return False, no_update
    if fg_string:
        return True, "Select bonders to add functional group factory"
    return True, "Input SMARTS string and select bonders to add functional group factory"


@callback(
    Output("bb-modal-stack", "close", allow_duplicate=True),
    Output("bbs", "data", allow_duplicate=True),
    Output("fg-select", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Output("fg-factory-select", "value", allow_duplicate=True),
    Output("notifications", "sendNotifications", allow_duplicate=True),
    Input("fg-factory-add-button", "n_clicks"),
    State("bbs", "data"),
    State("bb-selected", "data"),
    State("fg-factory-select", "value"),
    State("fg-string-input", "value"),
    State("bonders-select", "value"),
    State("deleters-select", "value"),
    State("placers-select", "value"),
    prevent_initial_call=True,
)
def add_fg_factory(n_clicks, bb_data, selected_bb, fg_factory, fg_string, bonders, deleters, placers):
    bb_mol_data = bb_data[int(selected_bb)]["mol"]
    bb_mol = mol_from_dict(bb_mol_data)

    if fg_factory == "Ring amine factory":
        new_mol = stk.BuildingBlock.init_from_molecule(
            molecule=bb_mol,
            functional_groups=stk.RingAmineFactory()
        )
    else:
        new_mol = stk.BuildingBlock.init_from_molecule(
            molecule=bb_mol,
            functional_groups=stk.SmartsFunctionalGroupFactory(
                fg_string,
                [int(i) for i in bonders],
                [int(i) for i in deleters],
                # None means placers default to the bonders (TODO: make note/tooltip/info about this)
                [int(i) for i in placers] or None,
            ),
        )
    new_fgs = mol_to_dict(new_mol)["functional_groups"] or []
    if fg_factory != "Ring amine factory":
        # SmartsFunctionalGroupFactory only makes generic functional groups
        fg_type = get_fg_factory_type(
            fg_factory, [int(i) for i in bonders], [int(i) for i in deleters]
        )
        for fg in new_fgs:
            fg["type"] = fg_type
    description = "ring amine" if fg_factory == "Ring amine factory" else f"SMARTS {fg_string}"
    bb_patch, options, selected_fg, notification = save_new_fgs(bb_data, selected_bb, new_fgs, description)
    return "fg-factory-modal", bb_patch, options, selected_fg, None, notification
