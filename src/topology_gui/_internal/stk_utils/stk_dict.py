import stk
import atomlite

def mol_to_dict(mol: stk.Molecule) -> dict:
    """
    Get a dictionary version of an stk Molecule.
    """
    functional_groups = None
    placer_ids = None
    if isinstance(mol, stk.BuildingBlock):
        functional_groups = mol.get_functional_groups()
        # dictionary with functional group id as key and value as dictionary of atoms and their roles
        # drop down turns factory into this dictionary (safer to pass through)
        placer_ids = list(mol.get_placer_ids())
    return {
        "atomlite": mol.to_atomlite(),
        # "functional_groups": functional_groups,
        "placer_ids": placer_ids
    }



def mol_from_dict(data: dict) -> stk.BuildingBlock:
    """
    Get an stk BuildingBlock from a dictionary.
    """
    rdkit_molecule = atomlite.json_to_rdkit(data["atomlite"])
    # functional_groups = data["functional_groups"]
    return stk.BuildingBlock.init_from_rdkit_mol(
        molecule=rdkit_molecule,
        # functional_groups=functional_groups,
        placer_ids=data["placer_ids"]
    )