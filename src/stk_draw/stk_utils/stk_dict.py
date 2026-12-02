import stk
import atomlite
from rdkit import Chem
from rdkit.Chem import AllChem
# Clean up in stk.BuildingBlock.init_from_file
from stk._internal.utilities.utilities import remake


def mol_to_dict(mol: stk.Molecule) -> dict:
    """
    Get a dictionary version of an stk Molecule.
    """
    functional_groups = None
    placer_ids = None
    if isinstance(mol, stk.BuildingBlock):
        functional_groups_list = mol.get_functional_groups()
        if functional_groups_list:
            functional_groups = []
        for functional_group in functional_groups_list:
            functional_groups.append(
                {
                    "atoms": list(functional_group.get_atom_ids()),
                    "bonders": list(functional_group.get_bonder_ids()),
                    "deleters": list(functional_group.get_deleter_ids()),
                    "placers": list(functional_group.get_placer_ids()),
                }
            )
        placer_ids = list(mol.get_placer_ids())
    return {
        "atomlite": mol.to_atomlite(),
        "functional_groups": functional_groups,
        "placer_ids": placer_ids,
    }


def mol_from_dict(data: dict) -> stk.BuildingBlock:
    """
    Get an stk BuildingBlock from a dictionary.
    """
    rdkit_molecule = atomlite.json_to_rdkit(data["atomlite"])
    mol = stk.BuildingBlock.init_from_rdkit_mol(
        molecule=rdkit_molecule, placer_ids=data["placer_ids"]
    )
    atoms = {atom.get_id(): atom for atom in mol.get_atoms()}
    if data["functional_groups"]:
        functional_groups = []
        for functional_group in data["functional_groups"]:
            functional_groups.append(
                stk.GenericFunctionalGroup(
                    atoms=[atoms[id] for id in functional_group["atoms"]],
                    bonders=[atoms[id] for id in functional_group["bonders"]],
                    deleters=[
                        atoms[id] for id in functional_group["deleters"]
                    ],
                    placers=[atoms[id] for id in functional_group["placers"]],
                )
            )
        return stk.BuildingBlock.init_from_molecule(
            molecule=mol, functional_groups=functional_groups
        )
    else:
        return mol


def smiles_to_mol(smiles: str) -> stk.BuildingBlock:
    """
    Get an stk BuildingBlock from SMILES.

    TODO: Set position_matrix=[[0., 0., 0.]] explicitly for BuildingBlock initialization
    to avoid ETKDG failure for metal atoms.
    """
    # metal = False
    # position_matrix=[[0., 0., 0.]]
    return stk.BuildingBlock(
        smiles=smiles,
    )


def mol_from_file(contents: bytes) -> stk.BuildingBlock:
    """
    Get an stk BuildingBlock from the contents of a .mol or .sdf file,
    keeping its geometry. Only the first molecule of an .sdf file is read.

    Raises:
        ValueError: If the file has no molecule.
    """
    rdkit_molecule = Chem.MolFromMolBlock(
        contents.decode(), sanitize=False, removeHs=False
    )
    if rdkit_molecule is None or rdkit_molecule.GetNumAtoms() == 0:
        raise ValueError("No molecule found in file")

    # From BuildingBlock.init_from_file
    # This remake needs to be here because molecules loaded
    # with rdkit often have issues, because rdkit tries to do
    # bits of structural analysis like stereocenters. Remake
    # gets rid of all this problematic metadata.
    return stk.BuildingBlock.init_from_rdkit_mol(remake(rdkit_molecule))


def smiles_from_dict(data: dict) -> str:
    """
    Get SMILES from a dictionary.
    """
    if data and data["atomlite"]:
        rdkit_molecule = atomlite.json_to_rdkit(data["atomlite"])
        return Chem.MolToSmiles(rdkit_molecule)
    return ""


def canonical_smiles(smiles: str) -> str:
    """
    Get a canonical form of a SMILES string for comparing molecules.
    """
    return Chem.MolToSmiles(Chem.MolFromSmiles(smiles)) if smiles else ""


def smiles_to_molblock(smiles: str) -> str:
    """
    Get a molfile with 2D coordinates from SMILES.
    Used by the molecule editor.
    """
    rdkit_molecule = Chem.MolFromSmiles(smiles)
    if rdkit_molecule is None:
        raise ValueError(f"Invalid SMILES {smiles}")
    AllChem.Compute2DCoords(rdkit_molecule)
    return Chem.MolToMolBlock(rdkit_molecule)


def rdkit_mol_from_dict(data: dict) -> Chem.Mol | None:
    """
    Get rdkit molecule from a dictonary.
    """
    if data and data["atomlite"]:
        return atomlite.json_to_rdkit(data["atomlite"])
