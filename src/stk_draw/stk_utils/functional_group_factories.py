"""
Functional group factories available in stk.
"""

import stk
from rdkit import Chem

# factory label -> (functional group string, default bonders, default deleters, default placers)
# SMARTS string modified from stk documentation/factories to have explicit bonding information
# https://www.daylight.com/dayhtml_tutorials/languages/smarts/smarts_examples.html
# https://www.daylight.com/dayhtml/doc/theory/theory.smarts.html
FUNCTIONAL_GROUP_FACTORIES = {
    "Alcohol factory": ("[*]-[OX2]-[H]", (1,), (2,), None), # Original SMARTS string: "[*][O][H]"
    "Aldehyde factory": ("[*]~[CX3](=[OX1])-[H]", (1,), (2,), None), # Original SMARTS string: "[*][C](=[O])[H]"
    "Amide factory": (
        "[*]~[CX3](=[OX1])-[NX3](-[H])-[H]",
        (1,),
        (3, 4, 5),
        None,
    ), # Original SMARTS string: "[*][C](=[O])[N]([H])[H]"
    "Boronic acid factory": (
        "[*]~[B](-[OX2H]-[H])-[OX2H]-[H]",
        (1,),
        (2, 3, 4, 5),
        None,
    ), # Original SMARTS string: "[*][B]([O][H])[O][H]"
    "Bromo factory": ("[*]-[Br]", (0,), (1,), None), # Original SMARTS string: "[*][Br]"
    "Carboxylic acid factory": (
        "[*]~[CX3](=[OX1])-[OX2H]-[H]",
        (1,),
        (3, 4),
        None,
    ), # Original SMARTS string: "[*][C](=[O])[O][H]"
    "Dibromo factory": ("[Br]-[#6]~[#6]-[Br]", (1, 2), (0, 3), None), # Original SMARTS string: "[Br][#6]~[#6][Br]"
    "Difluoro factory": ("[F]-[#6]~[#6]-[F]", (1, 2), (0, 3), None), # Original SMARTS string: "[F][#6]~[#6][F]"
    "Diol factory": (
        "[H]-[OX2]-[#6]~[#6]-[OX2]-[H]",
        (2, 3),
        (0, 1, 4, 5),
        None,
    ), # Original SMARTS string: "[H][O][#6]~[#6][O][H]"
    "Fluoro factory": ("[*]-[F]", (0,), (1,), None), # Original SMARTS string: "[*][F]"
    "Iodo factory": ("[*]-[I]", (0,), (1,), None), # Original SMARTS string: "[*][I]"
    "Primary amino factory": (
        "[*]~[N](-[H])-[H]",
        (1,),
        (2, 3),
        None,
    ), # Original SMARTS string: "[*][N]([H])[H]"
    "Pyridyl factory": ("[#6]~[#7X2]~[#6]", (1,), (), None), # Original SMARTS string: "[#6][#7X2][#6]"
    # RingAmineFactory takes no arguments
    "Ring amine factory": (
        "[N](-[H])(-[H])-[#6]~[#6](-[H])~[#6R1]",
        None,
        None,
        None,
    ), # Original SMARTS string: "[N]([H])([H])[#6]~[#6]([H])~[#6R1]"
    "Secondary amino factory": (
        "[H]-[N](-[#6])-[#6]",
        (1,),
        (0,),
        None,
    ), # Original SMARTS string: "[H][N]([#6])[#6]"
    "SMARTS functional group factory": ("", None, None, None),
    "Terminal alkene factory": (
        "[*]~[C](~[*])=[C](-[H])-[H]",
        (1,),
        (3, 4, 5),
        None,
    ), # Original SMARTS string: "[*][C]([*])=[C]([H])[H]"
    "Terminal alkyne factory": (
        "[*]-[C]#[C][H]",
        (1,),
        (2, 3),
        None,
    ), # Original SMARTS string: "[*][C]#[C][H]"
    "Thioacid factory": (
        "[*]-[C](=[OX1])-[S]-[H]",
        (1,),
        (3, 4),
        None,
    ), # Original SMARTS string: "[*][C](=[O])[S][H]"
    "Thiol factory": ("[*]-[SX2]-[H]", (1,), (2,), None), # Original SMARTS string: "[*][S][H]"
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
