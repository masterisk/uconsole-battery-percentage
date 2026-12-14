"""Check plugin entry points and host-exported symbols on the matching ARM64 panel."""
from pathlib import Path
import re
import subprocess
import sys

library = Path(sys.argv[1])
host = Path('/usr/bin/wf-panel-pi')


def exports(path):
    output = subprocess.check_output(['nm', '-D', '--defined-only', str(path)], text=True)
    return {line.split()[-1].split('@')[0] for line in output.splitlines() if line.split()}


required = {'create', 'destroy', 'config_params', 'display_name', 'package_name'}
missing = required - exports(library)
assert not missing, f'Missing plugin entry points: {missing}'
link = subprocess.run(['ldd', '-r', str(library)], text=True, capture_output=True)
output = link.stdout + link.stderr
assert 'not found' not in output, output
undefined = set(re.findall(r'undefined symbol: (\S+)', output))
missing = undefined - exports(host)
assert not missing, f'Plugin symbols not provided by installed panel: {missing}\n{output}'
print(f'Plugin ABI check passed: {len(undefined)} host symbols resolve against {host}.')
