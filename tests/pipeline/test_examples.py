"""Keep the example user databases in examples/ uploadable and consistent."""
from collections import Counter
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = REPO_ROOT / "src"
EXAMPLES = REPO_ROOT / "examples"
BUNDLED_REF = SRC_DIR / "dfthub" / "resources" / "optimizer" / "Database_updated" / "ref"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from dfthub.archives import extract_geometry_archive  # noqa: E402
from dfthub.pipeline.evaluate_test_set import parse_ref_line  # noqa: E402

DATABASES = ("DARC", "SIE4x4", "TMB11", "YBDE18")
ELEMENTS = (
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn "
    "Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba "
    "La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb "
    "Bi Po At Rn"
).split()
ATOMIC_NUMBER = {symbol: z for z, symbol in enumerate(ELEMENTS, 1)}


def read_xyz(path):
    lines = path.read_text().splitlines()
    natom = int(lines[0].split()[0])
    charge, multiplicity = (int(value) for value in lines[1].split()[:2])
    atoms = [line.split() for line in lines[2:] if line.strip()]
    return natom, charge, multiplicity, atoms


def load_geometries(name, destination):
    extract_geometry_archive(EXAMPLES / f"{name}.tgz", destination)
    return {path.stem: read_xyz(path) for path in sorted((Path(destination) / name).glob("*.xyz"))}


class ExampleDatabaseTests(unittest.TestCase):
    def test_checksums_cover_every_file(self):
        listed = {}
        for line in (EXAMPLES / "SHA256SUMS").read_text().splitlines():
            digest, filename = line.split(maxsplit=1)
            listed[filename] = digest
        present = {path.name for path in EXAMPLES.iterdir() if path.name != "SHA256SUMS"}
        self.assertEqual(set(listed), present)
        for filename, digest in listed.items():
            with self.subTest(file=filename):
                self.assertEqual(hashlib.sha256((EXAMPLES / filename).read_bytes()).hexdigest(), digest)

    def test_archives_hold_one_directory_of_xyz_files(self):
        for name in DATABASES:
            with self.subTest(database=name), tempfile.TemporaryDirectory() as tmp:
                extract_geometry_archive(EXAMPLES / f"{name}.tgz", tmp)
                self.assertEqual([path.name for path in Path(tmp).iterdir()], [name])
                files = list((Path(tmp) / name).iterdir())
                self.assertTrue(files)
                self.assertTrue(all(path.suffix == ".xyz" and path.is_file() for path in files))

    def test_geometries_are_valid(self):
        for name in DATABASES:
            with tempfile.TemporaryDirectory() as tmp:
                geometries = load_geometries(name, tmp)
            for molecule, (natom, charge, multiplicity, atoms) in geometries.items():
                with self.subTest(database=name, molecule=molecule):
                    self.assertEqual(natom, len(atoms))
                    for atom in atoms:
                        self.assertEqual(len(atom), 4)
                        self.assertIn(atom[0], ATOMIC_NUMBER)
                        [float(value) for value in atom[1:]]
                    electrons = sum(ATOMIC_NUMBER[atom[0]] for atom in atoms) - charge
                    unpaired = multiplicity - 1
                    self.assertGreaterEqual(unpaired, 0)
                    self.assertLessEqual(unpaired, electrons)
                    self.assertEqual((electrons - unpaired) % 2, 0)

    def test_references_match_geometries(self):
        for name in DATABASES:
            with tempfile.TemporaryDirectory() as tmp:
                geometries = load_geometries(name, tmp)
            used = set()
            lines = (EXAMPLES / f"{name}.ref").read_text().splitlines()
            self.assertTrue(lines)
            for line in lines:
                with self.subTest(database=name, line=line):
                    # Even-column format with the reference energy in kcal/mol.
                    self.assertEqual(len(line.split()) % 2, 0)
                    coeffs, names, _, ratio, scale = parse_ref_line(line)
                    self.assertEqual((ratio, scale), (1.0, 1.0))
                    self.assertTrue(set(names) <= set(geometries), sorted(set(names) - set(geometries)))
                    used.update(names)
                    atoms, charge = Counter(), 0
                    for coeff, molecule in zip(coeffs, names):
                        for atom in geometries[molecule][3]:
                            atoms[atom[0]] += coeff
                        charge += coeff * geometries[molecule][1]
                    atoms = {element: count for element, count in atoms.items() if count}
                    # Reactions conserve atoms and charge; only a bare proton
                    # (no electrons, zero energy) may be left out.
                    self.assertIn((atoms, charge), [({}, 0), ({"H": -1}, -1)])
            self.assertEqual(used, set(geometries), f"{name}: unused geometries")

    def test_tmb11_matches_bundled_reference(self):
        def rows(path):
            return [parse_ref_line(line) for line in path.read_text().splitlines() if line.split()]
        self.assertEqual(rows(EXAMPLES / "TMB11.ref"), rows(BUNDLED_REF / "TMB11_ref"))


if __name__ == "__main__":
    unittest.main()
