"""
Building blocks store data.

The building-blocks store is a list of records:

    {"name": str, "mol": mol dict, "vertices": list[int] | None}

Names are unique. If no building block has vertices listed, stk assigns them to
vertices by their order in the list. Otherwise every building block must
have vertices.
"""

from collections import abc

import stk

from stk_utils.stk_dict import mol_from_dict


def bbs_from_data(
    bb_data: list[dict],
) -> list[stk.BuildingBlock] | dict[stk.BuildingBlock, tuple[int, ...]]:
    """
    Get building blocks in the form a stk topology graph accepts.
    """
    # Only save molecules with atoms
    mols = []
    vertices = []
    for bb in bb_data:
        if bb["mol"]:
            mols.append(mol_from_dict(bb["mol"]))
            vertices.append(bb["vertices"])
    # mols = [mol_from_dict(bb["mol"]) for bb in bb_data]
    # vertices = [bb["vertices"] for bb in bb_data]
    if all(v is None for v in vertices):
        return mols
    if any(v is None for v in vertices):
        raise ValueError("Either all or no building blocks need vertices.")
    return {mol: tuple(v) for mol, v in zip(mols, vertices)}


def get_bb_data(bb_data: list[dict], name: str) -> dict:
    """
    Get the record of the building block with the given name.
    """
    return next(bb for bb in bb_data if bb["name"] == name)


def unique_bb_name(bb_data: list[dict], base: str = "bb") -> str:
    """
    Get a building block name not already used in bb_data.
    """
    names = {bb["name"] for bb in bb_data}
    i = 1
    while f"{base}{i}" in names:
        i += 1
    return f"{base}{i}"
