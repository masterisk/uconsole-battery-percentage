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
    target = None
    try:
        arch = runner(['dpkg', '--print-architecture'], check=True, text=True, capture_output=True).stdout.strip()
        found['architecture'] = arch
        if arch != manifest['architecture']:
            issues.append(f"Requires {manifest['architecture']}; found {arch}")
        names = sorted({name for entry in manifest['targets'] for name in entry['requires']})
        for name in names:
            result = runner(['dpkg-query', '-W', '-f=${db:Status-Status}:${Version}', name], text=True, capture_output=True)
            status, _, reported_version = result.stdout.strip().partition(':')
            version = reported_version if result.returncode == 0 and status == 'installed' else None
            found[name] = version
        target = next((entry for entry in manifest['targets'] if all(found.get(name) == version for name, version in entry['requires'].items())), None)
        if target is None:
            installed = ', '.join(f'{name} {found.get(name) or "not installed"}' for name in names)
            supported = '; '.join(', '.join(f'{name} {version}' for name, version in entry['requires'].items()) for entry in manifest['targets'])
            issues.append(f'No matching build for {installed}. Supported combinations: {supported}. Do not downgrade your desktop or bypass this check.')
    except (OSError, subprocess.CalledProcessError) as error:
        issues.append(str(error))
    return {'compatible': not issues, 'installed': found, 'issues': issues,
            'target': target['id'] if target else None,
            'artifact': target['artifact'] if target else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    result = compatibility()
    if args.json:
        print(json.dumps(result, indent=2))
    elif result['compatible']:
        print(f"Compatible: use {result['artifact']}")
    else:
        print('Not compatible:\n' + '\n'.join(result['issues']))
    return 0 if result['compatible'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
