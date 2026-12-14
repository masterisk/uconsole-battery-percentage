import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name == 'posix' and shutil.which('sh'), 'POSIX shell required')
class MaintainerScriptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.plugin = self.base / 'libbatt.so'
        self.plugin.write_text('original')
        tools = self.base / 'bin'
        tools.mkdir()
        query = tools / 'dpkg-query'
        query.write_text('#!' + sys.executable + '\nimport os,sys\nprint("installed:" + (os.environ.get("TEST_PANEL", "1.13") if sys.argv[-1] == "wf-panel-pi" else os.environ.get("TEST_BATTERY", "1.3")), end="")\n')
        divert = tools / 'dpkg-divert'
        divert.write_text('#!' + sys.executable + '''
import os,sys,json
from pathlib import Path
root=Path(os.environ['TEST_ROOT'])
owner=root/'owner'
plugin=root/'libbatt.so'
backup=root/'libbatt.so.distrib'
args=sys.argv[1:]
if '--listpackage' in args:
 print(owner.read_text() if owner.exists() else '')
elif '--add' in args:
 if backup.exists(): raise SystemExit(2)
 if plugin.exists(): plugin.rename(backup)
 owner.write_text(args[args.index('--package')+1])
elif '--remove' in args:
 if plugin.exists(): raise SystemExit(2)
 if backup.exists(): backup.rename(plugin)
 owner.unlink()
else: raise SystemExit(3)
''')
        query.chmod(0o755)
        divert.chmod(0o755)
        self.env = dict(os.environ, PATH=str(tools) + os.pathsep + os.environ['PATH'], TEST_ROOT=str(self.base))
        self.requirements = 'wf-panel-pi:1.13 wfplug-batt:1.3'

    def script(self, name, action, success=True):
        generated = self.base / name
        generated.write_text((ROOT / 'packaging' / name).read_text().replace('@REQUIREMENTS@', self.requirements))
        result = subprocess.run(['sh', str(generated), action], env=self.env, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result

    def test_install_upgrade_remove_restores_original(self):
        self.script('preinst', 'install')
        self.assertEqual((self.base / 'libbatt.so.distrib').read_text(), 'original')
        self.plugin.write_text('enhanced')
        self.script('preinst', 'upgrade')
        self.script('postrm', 'upgrade')
        self.assertEqual((self.base / 'libbatt.so.distrib').read_text(), 'original')
        self.plugin.unlink()  # dpkg removes the enhancement's file before postrm.
        self.script('postrm', 'remove')
        self.assertEqual(self.plugin.read_text(), 'original')
        self.script('postrm', 'purge')
        self.assertEqual(self.plugin.read_text(), 'original')

    def test_failed_install_restores_diverted_plugin(self):
        self.script('preinst', 'install')
        self.script('postrm', 'abort-install')
        self.assertEqual(self.plugin.read_text(), 'original')

    def test_foreign_diversion_is_untouched(self):
        (self.base / 'owner').write_text('another-package')
        self.script('preinst', 'install', success=False)
        self.script('postrm', 'abort-install')
        self.assertEqual(self.plugin.read_text(), 'original')
        self.assertEqual((self.base / 'owner').read_text(), 'another-package')

    def test_incompatible_panel_changes_no_files(self):
        self.env['TEST_PANEL'] = '1.43'
        self.script('preinst', 'install', success=False)
        self.assertEqual(self.plugin.read_text(), 'original')
        self.assertFalse((self.base / 'owner').exists())

    def test_new_target_accepts_only_its_matching_pair(self):
        self.requirements = 'wf-panel-pi:1.43 wfplug-batt:1.13'
        self.env['TEST_PANEL'] = '1.43'
        self.script('preinst', 'install', success=False)
        self.assertFalse((self.base / 'owner').exists())
        self.env['TEST_BATTERY'] = '1.13'
        self.script('preinst', 'install')
        self.assertEqual((self.base / 'libbatt.so.distrib').read_text(), 'original')


class ManifestTests(unittest.TestCase):
    def test_artifact_and_compatibility_are_explicit(self):
        manifest = json.loads((ROOT / 'enhancement.json').read_text())
        self.assertEqual([target['requires'] for target in manifest['targets']],
                         [{'wf-panel-pi': '1.13', 'wfplug-batt': '1.3'}, {'wf-panel-pi': '1.43', 'wfplug-batt': '1.13'}])
        self.assertEqual(len({target['artifact'] for target in manifest['targets']}), 2)
        self.assertEqual(manifest['architecture'], 'arm64')
