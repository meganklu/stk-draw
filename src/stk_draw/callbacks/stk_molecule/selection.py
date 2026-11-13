"""
stk Molecule Selection Callbacks
================================


Callbacks for selecting atoms and bonds (disabled).
"""

# @callback(
#     Output("mol-selected-atoms", "data", allow_duplicate=True),
#     Output("mol-selected-bonds", "data", allow_duplicate=True),
#     Output("notifications", "sendNotifications", allow_duplicate=True),
#     Input("mol-view", "clickInfo"),
#     State("graph-select-multiple", "children"),
#     State("mol", "data"),
#     State("mol-selected-atoms", "data"),
#     State("mol-selected-bonds", "data"),
#     prevent_initial_call=True,
# )
# def select_mol(info, select_multiple, mol_data, selected_atoms, selected_bonds):
#     if not info or "representationId" not in info:
#         raise PreventUpdate
#
#     multiple = select_multiple == "Disable select multiple"
#     # Selecting multiple keeps the selection of the other kind of object
#     other = no_update if multiple else None
#
#     point = np.array(info["worldPosition"])
#     mol = mol_from_dict(mol_data)
#     atoms = {atom.get_id(): atom for atom in mol.get_atoms()}
#     atom_ids = np.array(list(atoms.keys()))
#     atom_positions = mol.get_position_matrix()
#
#     if info["representationId"] in ("mol-atoms-rep", "mol-highlight-atoms-rep"):
#         # Select index of the atom closest to the mouse click position
#         atom_id = int(closest_vertex(point, atom_ids, atom_positions))
#         atom = atoms[atom_id]
#         x, y, z = atom_positions[atom_id]
#         if selected_atoms is not None and atom_id in selected_atoms:
#             # Deselect
#             selected_atoms.remove(atom_id)
#             return selected_atoms or None, other, no_update
#         return (
#             (selected_atoms or []) + [atom_id] if multiple else [atom_id],
#             other,
#             notify(
#                 f"Atom {atom_id}: {atom.__class__.__name__} at ({x:.2f}, {y:.2f}, {z:.2f})",
#                 "info",
#             ),
#         )
#
#     if info["representationId"] in ("mol-bonds-rep", "mol-highlight-bonds-rep"):
#         bonds = {}
#         for bond in mol.get_bonds():
#             atom1 = bond.get_atom1().get_id()
#             atom2 = bond.get_atom2().get_id()
#             bonds[(atom1, atom2)] = bond
#         bond_atom_ids = np.array(list(bonds.keys()))
#
#         (atom1_id, atom2_id) = closest_edge(
#             point, atom_ids, atom_positions, bond_atom_ids
#         )
#         atom1_id, atom2_id = sorted((int(atom1_id), int(atom2_id)))
#         selected_bond = [atom1_id, atom2_id]
#         if selected_bonds is not None and selected_bond in selected_bonds:
#             # Deselect
#             selected_bonds.remove(selected_bond)
#             return other, selected_bonds or None, no_update
#         bond = bonds.get((atom1_id, atom2_id)) or bonds.get(
#             (atom2_id, atom1_id)
#         )
#         element1 = atoms[atom1_id].__class__.__name__
#         element2 = atoms[atom2_id].__class__.__name__
#         order = bond.get_order() if bond is not None else "?"
#         return (
#             other,
#             (selected_bonds or []) + [selected_bond]
#             if multiple
#             else [selected_bond],
#             notify(
#                 f"Bond between atom {atom1_id} ({element1}) and atom {atom2_id} ({element2}) with order {order}",
#                 "info",
#             ),
#         )
#
#     raise PreventUpdate
