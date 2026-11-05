"""
Functional group factories available in stk.
"""

import stk
from rdkit import Chem

# factory label -> (functional group string, default bonders, default deleters, default placers)
FUNCTIONAL_GROUP_FACTORIES = { # TODO: change to have explicit single bonds to render query rdkit drawing correctly
    "Alcohol factory": ("[*][O][H]", (1,), (2,), None),
    "Aldehyde factory": ("[*][C](=[O])[H]", (1,), (2,), None),
    "Amide factory": (
        "[*][C](=[O])[N]([H])[H]",
        (1,),
        (3, 4, 5),
        None,
    ),
    "Boronic acid factory": (
        "[*][B]([O][H])[O][H]",
        (1,),
        (2, 3, 4, 5),
        None,
    ),
    "Bromo factory": ("[*][Br]", (0,), (1,), None),
    "Carboxylic acid factory": (
        "[*][C](=[O])[O][H]",
        (1,),
        (3, 4),
        None,
    ),
    "Dibromo factory": ("[Br][#6]~[#6][Br]", (1, 2), (0, 3), None),
    "Difluoro factory": ("[F][#6]~[#6][F]", (1, 2), (0, 3), None),
    "Diol factory": (
        "[H][O][#6]~[#6][O][H]",
        (2, 3),
        (0, 1, 4, 5),
        None,
    ),
    "Fluoro factory": ("[*][F]", (0,), (1,), None),
    "Iodo factory": ("[*][I]", (0,), (1,), None),
    "Primary amino factory": (
        "[*][N]([H])[H]",
        (1,),
        (2, 3),
        None,
    ),
    "Pyridyl factory": ("[#6][#7X2][#6]", (1,), (), None),
    # RingAmineFactory takes no arguments
    "Ring amine factory": (
        "[N]([H])([H])[#6]~[#6]([H])~[#6R1]",
        None,
        None,
        None,
    ),
    "Secondary amino factory": (
        "[H][N]([#6])[#6]",
        (1,),
        (0,),
        None,
    ),
    "SMARTS functional group factory": ("", None, None, None),
    "Terminal alkene factory": (
        "[*][C]([*])=[C]([H])[H]",
        (1,),
        (3, 4, 5),
        None,
    ),
    "Terminal alkyne factory": (
        "[*][C]#[C][H]",
        (1,),
        (2, 3),
        None,
    ),
    "Thioacid factory": (
        "[*][C](=[O])[S][H]",
        (1,),
        (3, 4),
        None,
    ),
    "Thiol factory": ("[*][S][H]", (1,), (2,), None),
}


def fg_factory_options() -> list[str]:
    """
    Get the functional group factories as options for a dropdown.
    """
    return list(FUNCTIONAL_GROUP_FACTORIES.keys())


def get_fg_factory_string(fg_factory: str) -> str:
    if fg_factory in FUNCTIONAL_GROUP_FACTORIES:
        fg_string, _, _, _ = FUNCTIONAL_GROUP_FACTORIES[fg_factory]
        return fg_string
    return ""

def get_fg_factory_defaults(fg_factory: str) -> tuple[list[int] | None, list[int] | None, list[int] | None]:
    if fg_factory in FUNCTIONAL_GROUP_FACTORIES:
        _, bonders, deleters, placers = FUNCTIONAL_GROUP_FACTORIES[fg_factory]
        return bonders, deleters, placers
    return None, None, None


def get_atom_indices(smarts_string: str) -> list[int]:
    if smarts_string:
        mol = Chem.MolFromSmarts(smarts_string)
        return [atom.GetIdx() for atom in mol.GetAtoms()]
    return []
