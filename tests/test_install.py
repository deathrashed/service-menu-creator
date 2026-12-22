import importlib.util
import os
import shutil
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/install.py'


class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.home = self.root / 'home with space'
        self.data = self.root / 'data'
        self.state = self.root / 'state'
        self.system = self.root / 'dolphin.desktop'
        self.system.write_text('[Desktop Entry]\nName=Dolphin\nExec=dolphin %u\n')
        spec = importlib.util.spec_from_file_location('installer', SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.env = patch.dict(os.environ, {'HOME': str(self.home), 'XDG_DATA_HOME': str(self.data), 'XDG_STATE_HOME': str(self.state)})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.desktop = patch.object(self.mod, 'SYSTEM_DOLPHIN_DESKTOP', self.system)
        self.desktop.start()
        self.addCleanup(self.desktop.stop)
        self.build = patch.object(self.mod, 'build_plugin', return_value=b'compiled plugin')
        self.build_mock = self.build.start()
        self.addCleanup(self.build.stop)

    def run_install(self, *args):
        return self.mod.main(list(args))

    def test_preview_creates_nothing_and_does_not_build(self):
        self.assertEqual(self.run_install('--nested'), 0)
        self.assertFalse(self.home.exists())
        self.assertFalse(self.data.exists())
        self.assertFalse(self.state.exists())
        self.build_mock.assert_not_called()

    def test_fresh_install_and_nested_integration(self):
        self.assertEqual(self.run_install('--apply', '--nested'), 0)
        app = self.home / 'Scripts/Development/Service-Menu-Creator'
        self.assertTrue(os.access(app, os.X_OK))
        self.assertTrue((app.parent / 'Service-Menu-Creator-Resources/quickview_theme.py').is_file())
        wrapper = app.parent / 'Launch-Dolphin-With-Menus'
        self.assertEqual((self.home / '.local/bin/dolphin').readlink(), wrapper)
        self.assertEqual((self.data / 'service-menu-creator/qt-plugins/kf6/kfileitemaction/service-menu-creator-plugin.so').read_bytes(), b'compiled plugin')
        self.assertIn('Exec="' + str(app) + '"', (self.data / 'applications/service-menu-creator.desktop').read_text())
        self.assertTrue((self.state / 'service-menu-creator/install-manifest.json').is_file())

    def test_conflicting_unowned_dolphin_wrapper_aborts_without_changes(self):
        target = self.home / '.local/bin/dolphin'
        target.parent.mkdir(parents=True)
        target.write_text('mine')
        self.assertNotEqual(self.run_install('--apply', '--nested'), 0)
        self.assertEqual(target.read_text(), 'mine')
        self.assertFalse((self.home / 'Scripts').exists())
        self.assertFalse(self.data.exists())

    def test_modified_owned_file_is_preserved_and_upgrade_refused(self):
        self.assertEqual(self.run_install('--apply'), 0)
        app = self.home / 'Scripts/Development/Service-Menu-Creator'
        app.write_text('my edit')
        self.assertNotEqual(self.run_install('--apply'), 0)
        self.assertEqual(app.read_text(), 'my edit')

    def test_identical_existing_files_can_be_adopted_and_upgraded(self):
        self.assertEqual(self.run_install('--apply'), 0)
        manifest = self.state / 'service-menu-creator/install-manifest.json'
        manifest.unlink()
        self.assertEqual(self.run_install('--apply'), 0)
        self.assertTrue(manifest.exists())
        self.assertEqual(self.run_install('--apply'), 0)

    def test_upgrade_backs_up_original_and_installs_new_version(self):
        fixture = self.root / 'repo'
        shutil.copytree(self.mod.ROOT / 'src', fixture / 'src')
        shutil.copytree(self.mod.ROOT / 'plugin', fixture / 'plugin')
        with patch.object(self.mod, 'ROOT', fixture):
            self.assertEqual(self.run_install('--apply'), 0)
            source = fixture / 'src/Service-Menu-Creator'
            old = source.read_bytes()
            source.write_bytes(old + b'\n# upgrade\n')
            self.assertEqual(self.run_install('--apply'), 0)
        target = self.home / 'Scripts/Development/Service-Menu-Creator'
        self.assertEqual(target.read_bytes(), old + b'\n# upgrade\n')
        backups = list((self.state / 'service-menu-creator').glob('backup-*/0'))
        self.assertTrue(any(path.read_bytes() == old for path in backups))

    def test_partial_failure_rolls_back_created_files(self):
        original = self.mod.write_target
        def fail_second(path, value):
            if path.name == 'quickview_theme.py':
                raise OSError('simulated failure')
            original(path, value)
        with patch.object(self.mod, 'write_target', side_effect=fail_second):
            self.assertNotEqual(self.run_install('--apply'), 0)
        self.assertFalse((self.home / 'Scripts/Development/Service-Menu-Creator').exists())
        self.assertFalse((self.state / 'service-menu-creator/install-manifest.json').exists())

    def test_foreign_manifest_is_not_overwritten(self):
        manifest = self.state / 'service-menu-creator/install-manifest.json'
        manifest.parent.mkdir(parents=True)
        manifest.write_text('my notes')
        self.assertNotEqual(self.run_install('--apply'), 0)
        self.assertEqual(manifest.read_text(), 'my notes')
        self.assertFalse(self.home.exists())


if __name__ == '__main__':
    unittest.main()
