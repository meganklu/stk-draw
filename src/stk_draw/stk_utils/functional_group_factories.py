"""
Functional group factories available in stk.
"""

import stk
from rdkit import Chem

# factory label -> (stk class, functional group string, default bonders, default deleters, default placers)
FUNCTIONAL_GROUP_FACTORIES = {
    "Alcohol factory": (stk.AlcoholFactory, "[*][O][H]", (1,), (2,), None),
    "Aldehyde factory": (stk.AldehydeFactory, "[*][C](=[O])[H]", (1,), (2,), None),
    "Amide factory": (
        stk.AmideFactory,
        "[*][C](=[O])[N]([H])[H]",
        (1,),
        (3, 4, 5),
        None,
    ),
    "Boronic acid factory": (
        stk.BoronicAcidFactory,
        "[*][B]([O][H])[O][H]",
        (1,),
        (2, 3, 4, 5),
        None,
    ),
    "Bromo factory": (stk.BromoFactory, "[*][Br]", (0,), (1,), None),
    "Carboxylic acid factory": (
        stk.CarboxylicAcidFactory,
        "[*][C](=[O])[O][H]",
        (1,),
        (3, 4),
        None,
    ),
    "Dibromo factory": (stk.DibromoFactory, "[Br][#6]~[#6][Br]", (1, 2), (0, 3), None),
    "Difluoro factory": (stk.DifluoroFactory, "[F][#6]~[#6][F]", (1, 2), (0, 3), None),
    "Diol factory": (
        stk.DiolFactory,
        "[H][O][#6]~[#6][O][H]",
        (2, 3),
        (0, 1, 4, 5),
        None,
    ),
    "Fluoro factory": (stk.FluoroFactory, "[*][F]", (0,), (1,), None),
    "Iodo factory": (stk.IodoFactory, "[*][I]", (0,), (1,), None),
    "Primary amino factory": (
        stk.PrimaryAminoFactory,
        "[*][N]([H])[H]",
        (1,),
        (2, 3),
        None,
    ),
    # RingAmineFactory takes no arguments
    "Ring amine factory": (
        stk.RingAmineFactory,
        "[N]([H])([H])[#6]~[#6]([H])~[#6R1]",
        None,
        None,
        None,
    ),
    "Secondary amino factory": (
        stk.SecondaryAminoFactory,
        "[H][N]([#6])[#6]",
        (1,),
        (0,),
        None,
    ),
    "SMARTS functional group factory": (stk.SmartsFunctionalGroupFactory, "", None, None, None),
    "Terminal alkene factory": (
        stk.TerminalAlkeneFactory,
        "[*][C]([*])=[C]([H])[H]",
        (1,),
        (3, 4, 5),
        None,
    ),
    "Terminal alkyne factory": (
        stk.TerminalAlkyneFactory,
        "[*][C]#[C][H]",
        (1,),
        (2, 3),
        None,
    ),
    "Thioacid factory": (
        stk.ThioacidFactory,
        "[*][C](=[O])[S][H]",
        (1,),
        (3, 4),
        None,
    ),
    "Thiol factory": (stk.ThiolFactory, "[*][S][H]", (1,), (2,), None),
}


def fg_factory_options() -> list[str]:
    """
    Get the functional group factories as options for a dropdown.
    """
    return list(FUNCTIONAL_GROUP_FACTORIES.keys())


def get_fg_factory_class(fg_factory: str): # TODO: figure out return type
    if fg_factory in FUNCTIONAL_GROUP_FACTORIES:
        fg_factory_class, _, _, _, _ = FUNCTIONAL_GROUP_FACTORIES[fg_factory]
        return fg_factory_class
    return None


def get_fg_factory_string(fg_factory: str) -> str:
    if fg_factory in FUNCTIONAL_GROUP_FACTORIES:
        _, fg_string, _, _, _ = FUNCTIONAL_GROUP_FACTORIES[fg_factory]
        return fg_string
    return ""

def get_fg_factory_defaults(fg_factory: str) -> tuple[list[int] | None, list[int] | None, list[int] | None]:
    if fg_factory in FUNCTIONAL_GROUP_FACTORIES:
        _, _, bonders, deleters, placers = FUNCTIONAL_GROUP_FACTORIES[fg_factory]
        return bonders, deleters, placers
    return None, None, None


def get_atom_indices(smarts_string: str) -> list[int]:
    if smarts_string:
        mol = Chem.MolFromSmarts(smarts_string)
        return [atom.GetIdx() for atom in mol.GetAtoms()]
    return []
