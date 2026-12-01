"""tools/build_engine.py accepts only a `git archive` of the pinned DFT commit."""
import importlib.util
import io
from pathlib import Path
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('build_engine', ROOT / 'tools/build_engine.py')
build_engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_engine)


def write_archive(path, commit, files):
    """Write a tarball shaped like `git archive --prefix=pyscf-dft/` output."""
    with tarfile.open(path, 'w:gz', format=tarfile.PAX_FORMAT,
                      pax_headers={'comment': commit} if commit else None) as handle:
        for name, data in files.items():
            member = tarfile.TarInfo(name)
            member.size = len(data)
            handle.addfile(member, io.BytesIO(data))


@unittest.skipUnless(hasattr(tarfile, 'data_filter'), 'needs tarfile extraction filters')
class SourceArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / 'build/pyscf'

    def tearDown(self):
        self.temp.cleanup()

    def test_pinned_archive_is_unpacked(self):
        archive = self.root / 'source.tar.gz'
        write_archive(archive, build_engine.COMMIT, {
            'pyscf-dft/setup.py': b'# setup\n', 'pyscf-dft/pyscf/__init__.py': b'__version__ = "2.14.0"\n'})
        build_engine.extract_source_archive(archive, self.source)
        self.assertEqual((self.source / 'setup.py').read_bytes(), b'# setup\n')
        self.assertTrue((self.source / 'pyscf/__init__.py').is_file())
        self.assertEqual([path.name for path in self.source.parent.iterdir()], ['pyscf'])

    def test_other_commit_or_plain_tarball_is_refused(self):
        for commit in ('0' * 40, None):
            with self.subTest(commit=commit):
                archive = self.root / f'{commit}.tar.gz'
                write_archive(archive, commit, {'pyscf-dft/setup.py': b''})
                with self.assertRaisesRegex(RuntimeError, 'not a git archive of the pinned DFT commit'):
                    build_engine.extract_source_archive(archive, self.source)
                self.assertFalse(self.source.exists())

    def test_unsafe_member_is_refused(self):
        archive = self.root / 'unsafe.tar.gz'
        write_archive(archive, build_engine.COMMIT, {'pyscf-dft/setup.py': b'', '../escape.txt': b'x'})
        with self.assertRaises(tarfile.FilterError):
            build_engine.extract_source_archive(archive, self.source)
        self.assertFalse((self.root / 'build/escape.txt').exists())
        self.assertFalse(self.source.exists())


if __name__ == '__main__':
    unittest.main()
