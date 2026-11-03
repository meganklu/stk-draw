"""
Functional Groups Callbacks
========================


Callbacks for editing and rendering the functional groups of building blocks.

Sections: TODO
"""


from dash import (
    callback,
    ctx,
    Input,
    Output,
    State,
    no_update,
    Patch,
)
from dash.exceptions import PreventUpdate
import time
import stk

from stk_utils.stk_dict import mol_from_dict, mol_to_dict
from stk_utils.building_blocks import get_bb_data
from stk_utils.functional_group_factories import get_fg_factory_string, get_fg_factory_defaults, get_atom_indices, get_fg_factory_class
from mesh_states.stk_molecule import (
    atoms_mesh_state,
    bonds_mesh_state,
)
from mesh_states.selection import highlight_spheres_mesh_state
from mesh_states.empty import EMPTY_COLORED_MESH_STATE


@callback(
    Output("fg-bonds-mesh", "state"),
    Output("fg-atoms-mesh", "state"),
    Output("functional-group-view", "triggerResetCamera"),
    Input("selected-bb", "data"),
    Input("tube-radius", "data"),
    Input("sphere-radius", "data"),
    Input("building-blocks", "data"),
    Input("color-mode-switch", "value"),
)
def render_fg_bb(selected_bb, tube_radius, sphere_radius, bb_data, color_mode_switch):
    # Keep the camera when only the atom colors change
    reset = no_update if ctx.triggered_id == "color-mode-switch" else time.time()
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            return (
                bonds_mesh_state(bb, sphere_radius * 3, tube_radius * 3, color_mode_switch),
                atoms_mesh_state(bb, sphere_radius * 3, color_mode_switch),
                reset,
            )
    return EMPTY_COLORED_MESH_STATE, EMPTY_COLORED_MESH_STATE, reset


@callback(
    Output("fg-highlight-atom-mesh", "state"),
    Output("fg-highlight-atom-rep", "actor"),
    Input("selected-bb-atoms", "data"),
    Input("sphere-radius", "data"),
    Input("selected-bb", "data"),
    Input("building-blocks", "data"),
)
def render_fg_bb_selected_atoms(selected_atoms, sphere_radius, selected_bb, bb_data):
    if selected_atoms and selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            bb = mol_from_dict(bb_mol_data)
            all_positions = bb.get_position_matrix()
            positions = []
            for id in selected_atoms:
                positions.append(all_positions[id])
            return (
                highlight_spheres_mesh_state(positions, sphere_radius * 3),
                {"visibility": True},
            )
    return no_update, {"visibility": False}


@callback(
    Output("edit-fg-modal", "is_open", allow_duplicate=True),
    Input("edit-fgs-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_edit_fg_modal(n_clicks):
    return True


@callback(
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Input("building-blocks", "data"),
    Input("selected-bb", "data"),
    prevent_initial_call=True,
)
def set_selected_bb_fgs(bb_data, selected_bb):
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"]
    return []

@callback(
    Output("fg-select", "options"),
    Input("selected-bb-fgs", "data"),
)
def change_fg_options(fgs):
    if fgs:
        return [{"label": str(fg), "value": str(i)} for i, fg in enumerate(fgs)]
    return []


@callback(
    Output("select-fg-dropdown", "disabled"),
    Output("edit-fg-button", "disabled"),
    Output("delete-fg-button", "disabled"),
    Input("fg-select", "value"),
)
def enable_edit_fg_buttons(selected):
    if selected:
        return False, False, False
    return True, True, True


@callback(
    Output("select-fg-tooltip", "style"),
    Output("edit-fg-tooltip", "style"),
    Output("delete-fg-tooltip", "style"),
    Input("select-fg-dropdown", "disabled"),
    Input("edit-fg-button", "disabled"),
    Input("delete-fg-button", "disabled"),
)
def enable_edit_fg_tooltips(*disabled):
    return [{} if d else {"display": "none"} for d in disabled]


@callback(
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Input("delete-fg-button", "n_clicks"),
    State("fg-select", "value"),
    prevent_initial_call=True,
)
def delete_fg(n_clicks, selected):
    fg_patch = Patch()
    del fg_patch[int(selected)]
    return fg_patch, None


@callback(
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Input("reset-edit-fg-button", "n_clicks"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def reset_edit_fg_modal(n_clicks, selected_bb, bb_data):
    if selected_bb:
        bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
        if bb_mol_data:
            return bb_mol_data["functional_groups"], None
    return [], None


@callback(
    Output("building-blocks", "data", allow_duplicate=True),
    Input("save-edit-fg-button", "n_clicks"),
    State("selected-bb-fgs", "data"),
    State("selected-bb", "data"),
    State("building-blocks", "data"),
    prevent_initial_call=True,
)
def save_fgs(n_clicks, fgs, selected_bb, bb_data):
    if not selected_bb:
        raise PreventUpdate
    names = [bb["name"] for bb in bb_data]
    i = names.index(selected_bb)
    if not bb_data[i]["mol"]:
        raise PreventUpdate  # no molecule to store functional groups on

    bb_patch = Patch()
    bb_patch[i]["mol"]["functional_groups"] = fgs or []
    return bb_patch


@callback(
    Output("save-edit-fg-button", "n_clicks"),
    Input("edit-fg-modal", "is_open"),
    State("save-edit-fg-button", "n_clicks"),
)
def save_edit_fg_on_exit(is_open, n_clicks):
    if is_open:
        return no_update
    return n_clicks + 1


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-atoms-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_atoms(n_clicks, selected, fgs):
    return fgs[int(selected)]["atoms"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-bonders-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_bonders(n_clicks, selected, fgs):
    return fgs[int(selected)]["bonders"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-deleters-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_deleters(n_clicks, selected, fgs):
    return fgs[int(selected)]["deleters"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("select-fg-placers-button", "n_clicks"),
    State("fg-select", "value"),
    State("selected-bb-fgs", "data"),
    prevent_initial_call=True,
)
def select_fg_placers(n_clicks, selected, fgs):
    return fgs[int(selected)]["placers"]


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("deselect-fg-atoms-button", "n_clicks"),
    prevent_initial_call=True,
)
def select_fg_placers(n_clicks):
    return None


@callback(
    Output("selected-bb-atoms", "data", allow_duplicate=True),
    Input("fg-select", "value"),
    prevent_initial_call=True,
)
def deselect_fg_atoms(selected):
    return None


@callback(
    Output("add-fg-factory-modal", "is_open", allow_duplicate=True),
    Input("add-fg-factory-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_fg_factory_modal(n_clicks):
    return True


@callback(
    Output("add-fg-factory-modal", "is_open", allow_duplicate=True),
    Output("fg-factory-select", "value"),
    Input("add-smarts-fg-factory-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_add_smarts_fg_factory_modal(n_clicks):
    return True, "SMARTS functional group factory"


@callback(
    Output("fg-string-input", "readonly", allow_duplicate=True),
    Input("fg-string-button", "n_clicks"),
    prevent_initial_call=True,
)
def edit_fg_string(n_clicks):
    return False


@callback(
    Output("fg-string-input", "readonly", allow_duplicate=True),
    Input("fg-string-save-button", "n_clicks"),
    Input("fg-string-input", "n_submit"),
    Input("fg-string-input", "n_blur"),
    State("fg-string-input", "readonly"),
    prevent_initial_call=True,
)
def save_fg_string(button_n_clicks, input_n_submit, input_n_blur, input_readonly):
    if input_readonly:
        # Already saved (e.g., blur from clicking the save button)
        raise PreventUpdate
    return True


@callback(
    Output("fg-string-input", "readonly", allow_duplicate=True),
    Input("fg-string-input-listener", "event"),
    prevent_initial_call=True,
)
def fg_string_input_double_click(event):
    if event:
        return False


@callback(
    Output("fg-string-button", "style"),
    Output("fg-string-save-button", "style"),
    Input("fg-string-input", "readonly"),
)
def fg_string_buttons(readonly):
    if readonly:
        return {}, {"display": "none"}
    return {"display": "none"}, {}


@callback(
    Output("fg-string-input-listener", "events"),
    Output("fg-string-button-col", "style"),
    Input("fg-factory-select", "value"),
)
def enable_fg_string_edit(fg_factory):
    if fg_factory == "SMARTS functional group factory":
        return (
            [{"event": "dblclick", "props": ["target.value", "target.id"]}],
            {},
        )
    return [], {"display": "none"}


@callback(
    Output("fg-string-row", "style"),
    Output("fg-bonders-row", "style"),
    Output("fg-deleters-row", "style"),
    Output("fg-placers-row", "style"),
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
    Output("bonders-dropdown", "value"),
    Output("deleters-dropdown", "value"),
    Output("placers-dropdown", "value"),
    Input("bonders-dropdown", "options"),
    Input("deleters-dropdown", "options"),
    Input("placers-dropdown", "options"),
    Input("fg-factory-select", "value"),
)
def set_factory_defaults(bonders_options, deleters_options, placers_options, fg_factory):
    return get_fg_factory_defaults(fg_factory)


@callback(
    Output("bonders-dropdown", "options"),
    Output("deleters-dropdown", "options"),
    Output("placers-dropdown", "options"),
    Input("fg-string-input", "value"),
    Input("fg-string-input", "readonly"),
)
def set_factory_atom_options(fg_string, read_only):
    if read_only:
        options = get_atom_indices(fg_string)
        return options, options, options
    raise PreventUpdate


@callback(
    Output("add-fg-factory-save-button", "disabled"),
    Input("fg-factory-select", "value"),
    Input("fg-string-input", "value"),
    Input("bonders-dropdown", "value"),
)
def enable_add_fg_button(fg_factory, fg_string, bonders):
    if fg_factory == "Ring amine factory":
        return False
    if fg_string and bonders:
        return False
    return True


@callback(
    Output("add-fg-factory-modal", "is_open", allow_duplicate=True),
    Output("selected-bb-fgs", "data", allow_duplicate=True),
    Output("fg-select", "value", allow_duplicate=True),
    Input("add-fg-factory-save-button", "n_clicks"),
    State("building-blocks", "data"),
    State("selected-bb", "data"),
    State("selected-bb-fgs", "data"),
    State("fg-factory-select", "value"),
    State("fg-string-input", "value"),
    State("bonders-dropdown", "value"),
    State("deleters-dropdown", "value"),
    State("placers-dropdown", "value"),
    prevent_initial_call=True,
)
def add_fg_factory(n_clicks, bb_data, selected_bb, fgs, fg_factory, fg_string, bonders, deleters, placers):
    bb_mol_data = get_bb_data(bb_data, selected_bb)["mol"]
    bb_mol_data["functional_groups"] = fgs
    bb_mol = mol_from_dict(bb_mol_data)

    fg_factory_class = get_fg_factory_class(fg_factory)

    if fg_factory == "Ring amine factory":
        new_mol = stk.BuildingBlock.init_from_molecule(
            molecule=bb_mol,
            functional_groups=fg_factory_class()
        )

    if not deleters:
        deleters = []

    if fg_factory == "SMARTS functional group factory":
        new_mol = stk.BuildingBlock.init_from_molecule(
            molecule=bb_mol,
            functional_groups=fg_factory_class(fg_string, bonders, deleters, placers)
        )
    else:
        new_mol = stk.BuildingBlock.init_from_molecule(
            molecule=bb_mol,
            functional_groups=fg_factory_class(bonders, deleters, placers)
        )

    new_fgs = mol_to_dict(new_mol)["functional_groups"]
    return False, new_fgs, None
