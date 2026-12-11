#!/usr/bin/env python3
"""Build a native version-specific .deb without installing or upgrading packages."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from check import compatibility

ROOT = Path(__file__).resolve().parent


def run(*args, **kwargs):
    return subprocess.run(args, check=True, text=True, **kwargs)


def main():
    result = compatibility()
    if not result['compatible']:
        raise SystemExit('\n'.join(result['issues']))
    manifest = json.loads((ROOT / 'enhancement.json').read_text())
    for tool in ('meson', 'ninja', 'pkg-config', 'strip', 'dpkg-shlibdeps', 'dpkg-deb'):
        if not shutil.which(tool):
            raise SystemExit(f'Missing build tool: {tool}. See README; no packages were changed.')
    # This upstream release reports its pkg-config version as "undefined".
    # Check the installed Debian header package rather than that metadata.
    headers = run('dpkg-query', '-W', '-f=${Version}', 'wf-panel-pi-dev', capture_output=True).stdout.strip()
    if headers != '1.13':
        raise SystemExit(f'Requires wf-panel-pi-dev 1.13; found {headers}')
    build = ROOT / 'build'
    build.mkdir(exist_ok=True)
    native = build / 'native'
    if (native / 'build.ninja').exists():
        run('meson', 'setup', '--reconfigure', str(native), str(ROOT))
    else:
        run('meson', 'setup', str(native), str(ROOT))
    run('meson', 'compile', '-C', str(native))
    library = native / 'libbatt.so'
    # dpkg-shlibdeps needs source-package metadata in its working directory.
    debian = build / 'debian'
    debian.mkdir(exist_ok=True)
    (debian / 'control').write_text('Source: uconsole-battery-percentage\nSection: utils\nPriority: optional\nMaintainer: masterisk <masterisk@users.noreply.github.com>\n\nPackage: uconsole-battery-percentage\nArchitecture: arm64\nDescription: Battery percentage for wf-panel-pi 1.13\n')
    generated = run('dpkg-shlibdeps', '-O', '-e', str(library), cwd=build, capture_output=True).stdout
    dependencies = next(line.partition('=')[2] for line in generated.splitlines() if line.startswith('shlibs:Depends='))
    dependencies += ', ' + ', '.join(f'{name} (= {version})' for name, version in manifest['requires'].items())
    output = ROOT / 'dist'
    output.mkdir(exist_ok=True)
    destination = output / f"{manifest['package']}_{manifest['version']}_arm64.deb"
    with tempfile.TemporaryDirectory(prefix='package-', dir=build) as temporary:
        stage = Path(temporary)
        libdir = stage / 'usr/lib/aarch64-linux-gnu/wf-panel-pi'
        libdir.mkdir(parents=True)
        shutil.copyfile(library, libdir / 'libbatt.so')
        (libdir / 'libbatt.so').chmod(0o644)
        run('strip', '--strip-unneeded', str(libdir / 'libbatt.so'))
        doc = stage / 'usr/share/doc/uconsole-battery-percentage'
        doc.mkdir(parents=True)
        for name in ('LICENSE', 'COPYING.BSD', 'NOTICE.md', 'README.md', 'enhancement.json'):
            shutil.copyfile(ROOT / name, doc / name)
        (doc / 'copyright').write_text('\n\n'.join((ROOT / name).read_text() for name in ('NOTICE.md', 'COPYING.BSD', 'LICENSE')))
        control = stage / 'DEBIAN'
        control.mkdir()
        size = sum(p.stat().st_size for p in stage.rglob('*') if p.is_file()) // 1024 + 1
        (control / 'control').write_text(f'''Package: {manifest['package']}
Version: {manifest['version']}
Section: utils
Priority: optional
Architecture: arm64
Maintainer: masterisk <masterisk@users.noreply.github.com>
Depends: {dependencies}
Installed-Size: {size}
Homepage: https://github.com/masterisk/uconsole-battery-percentage
Description: Numeric battery percentage for wf-panel-pi 1.13
 Shows capacity beside the existing battery icon. Version-specific build
 for wfplug-batt 1.3, with package-managed restoration on removal.
''')
        for name in ('preinst', 'postinst', 'postrm'):
            shutil.copyfile(ROOT / 'packaging' / name, control / name)
            (control / name).chmod(0o755)
        run('dpkg-deb', '--root-owner-group', '--build', str(stage), str(destination))
    print(destination)


if __name__ == '__main__':
    main()
