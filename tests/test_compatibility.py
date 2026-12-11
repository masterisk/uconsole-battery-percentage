import subprocess
import unittest
from check import compatibility


class CompatibilityTests(unittest.TestCase):
    def runner(self, architecture='arm64', panel='1.13', battery='1.3'):
        def run(args, **kwargs):
            if args[0] == 'dpkg':
                value = architecture
            else:
                value = {'wf-panel-pi': panel, 'wfplug-batt': battery}[args[-1]]
            output = value if args[0] == 'dpkg' else ('installed:' + value if value else '')
            return subprocess.CompletedProcess(args, 0 if value else 1, output or '', '')
        return run

    def test_supported_configuration(self):
        self.assertTrue(compatibility(self.runner())['compatible'])

    def test_other_panels_and_architectures_are_refused(self):
        for kwargs in ({'panel': '1.43'}, {'architecture': 'amd64'}, {'battery': None}):
            with self.subTest(kwargs=kwargs):
                result = compatibility(self.runner(**kwargs))
                self.assertFalse(result['compatible'])
                self.assertTrue(result['issues'])

    def test_non_debian_host_is_reported(self):
        def missing(*args, **kwargs):
            raise FileNotFoundError('dpkg is not installed')
        self.assertFalse(compatibility(missing)['compatible'])
