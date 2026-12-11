#!/usr/bin/env python3
"""Report compatibility without changing packages, panel configuration, or files."""
import argparse
import json
from pathlib import Path
import subprocess


def compatibility(runner=subprocess.run):
    manifest = json.loads((Path(__file__).parent / 'enhancement.json').read_text())
    issues = []
    found = {}
    try:
        arch = runner(['dpkg', '--print-architecture'], check=True, text=True, capture_output=True).stdout.strip()
        found['architecture'] = arch
        if arch != manifest['architecture']:
            issues.append(f"Requires {manifest['architecture']}; found {arch}")
        for name, expected in manifest['requires'].items():
            result = runner(['dpkg-query', '-W', '-f=${db:Status-Status}:${Version}', name], text=True, capture_output=True)
            status, _, reported_version = result.stdout.strip().partition(':')
            version = reported_version if result.returncode == 0 and status == 'installed' else None
            found[name] = version
            if version != expected:
                issues.append(f"Requires {name} {expected}; found {version or 'not installed'}")
    except (OSError, subprocess.CalledProcessError) as error:
        issues.append(str(error))
    return {'compatible': not issues, 'installed': found, 'issues': issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    result = compatibility()
    if args.json:
        print(json.dumps(result, indent=2))
    elif result['compatible']:
        print('Compatible: ARM64, wf-panel-pi 1.13, wfplug-batt 1.3.')
    else:
        print('Not compatible:\n' + '\n'.join(result['issues']))
    return 0 if result['compatible'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
