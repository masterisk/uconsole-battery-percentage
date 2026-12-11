# uConsole Battery Percentage

Display a live numeric percentage beside the existing **wf-panel-pi** battery icon. Charging symbols, battery colors, and tooltip remain available; text follows the GTK panel font and theme.

This is a version-specific build of the Raspberry Pi `wfplug-batt` plugin, not a replacement desktop panel.

## Supported configuration

| Component | Required version |
| --- | --- |
| Architecture | ARM64 (`arm64`) |
| wf-panel-pi | **1.13** |
| wfplug-batt | **1.3** |

Tested on a CM4 uConsole running Debian Trixie. The panel's battery widget must already work. Other panel versions, architectures, and desktop environments are unsupported by this release. **Do not downgrade your desktop to install this enhancement.**

## Install a release

Download the `.deb` from [Releases](https://github.com/masterisk/uconsole-battery-percentage/releases), and clone this repository for the compatibility checker:

```sh
git clone https://github.com/masterisk/uconsole-battery-percentage.git
cd uconsole-battery-percentage
python3 check.py
```

If the check passes, preview the package transaction using the actual download path:

```sh
apt-get -s install /path/to/uconsole-battery-percentage_0.1.0_arm64.deb
```

Proceed only if the plan adds the enhancement without changing existing packages:

```sh
sudo apt install /path/to/uconsole-battery-percentage_0.1.0_arm64.deb
```

Log out and back in to reload the panel. Installation does not restart your desktop automatically.

## Remove / restore

```sh
sudo apt remove uconsole-battery-percentage
```

Log out and back in again. The package uses a Debian `dpkg-divert` diversion, preserving the plugin file it replaced and restoring that file on removal. It refuses to take over a diversion owned by another package. If your original plugin was already customized, removal restores that prior customization.

The exact panel/plugin dependencies prevent keeping this binary alongside an incompatible update. A future panel upgrade may require removing this enhancement first. Do not force package dependencies or copy this library onto other versions.

## Build from source

Build as your normal user on a supported ARM64 system. The build script checks compatibility, uses the installed panel headers, and never installs or upgrades packages.

Required build tools/headers: `build-essential`, `meson`, `ninja-build`, `pkg-config`, `dpkg-dev`, `libgtkmm-3.0-dev`, `wf-panel-pi-dev` **1.13**, `libgtk-layer-shell-dev`, and `libglm-dev`.

**Preview any dependency installation before approving it.** Header packages can pull in newer runtime or panel packages, even with apt's `--no-upgrade` option. Use an isolated matching build environment if the proposed transaction changes your desktop. The runtime `.deb` does not require development packages.

```sh
python3 build_deb.py
```

The package is written to `dist/`. Native libraries are stripped and their runtime dependencies are generated with `dpkg-shlibdeps`.

If development headers are already extracted locally rather than installed, point `CFLAGS` and `CXXFLAGS` at their include directory before the first build. The installed `wf-panel-pi-dev` headers must still match 1.13.

## Future enhancement selector

`enhancement.json` contains this component's identity, supported versions, package name, and install/remove actions. A future selector can call `python3 check.py --json`, show compatibility, and offer this component independently of [AIO Radio Controls](https://github.com/masterisk/uconsole-aio-controls).

The manifest is data; a selector should validate compatibility and preview package-manager changes before executing an install. There is no selector app in this repository yet.

## Development and licensing

```sh
python3 -m unittest discover -s tests -v
```

On a GTK build host with an accessible display, also exercise the actual drawing function without creating a visible window:

```sh
BATTERY_RENDER_TEST=1 python3 -m unittest discover -s tests -v
```

Sources are based on Raspberry Pi `pplug-batt` 1.3. The combined plugin includes GPL-2.0-or-later battery-monitor code and BSD-3-Clause Raspberry Pi code; all original file notices are retained. See [NOTICE.md](NOTICE.md), [LICENSE](LICENSE), and [COPYING.BSD](COPYING.BSD). Source and build instructions accompany binary releases.
