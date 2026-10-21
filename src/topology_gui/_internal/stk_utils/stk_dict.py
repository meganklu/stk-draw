import stk
import atomlite

def mol_to_dict(mol: stk.ConstructedMolecule) -> dict:
    """
    Get a dictionary version of an stk ConstructedMolecule.
    """
    return mol.to_atomlite()



def mol_from_dict(data: dict) -> stk.ConstructedMolecule:
    """
    Get an stk ConstructedMolecule from a dictionary.
    """
    rdkit_molecule = atomlite.json_to_rdkit(data)
    return stk.BuildingBlock.init_from_rdkit_mol(rdkit_molecule)