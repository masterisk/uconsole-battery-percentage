# uConsole Battery Percentage

Display a live numeric percentage beside the existing **wf-panel-pi** battery icon. Charging symbols, battery colors, and tooltip remain available; text follows the GTK panel font and theme.

This provides separate version-specific builds of the Raspberry Pi `wfplug-batt` plugin, not a replacement desktop panel.

## Supported configurations

| Build | wf-panel-pi | wfplug-batt | Release asset suffix |
| --- | --- | --- | --- |
| Current panel API | **1.43** | **1.13** | `+panel1.43_arm64.deb` |
| Legacy panel API | **1.13** | **1.3** | `+panel1.13_arm64.deb` |

Both packages target ARM64 (`arm64`) Debian Trixie. The panel's battery widget must already work. Other version pairs, architectures, and desktop environments are unsupported. **Do not downgrade your desktop or bypass the check to install this enhancement.**

If you see `Requires wf-panel-pi 1.13; found 1.43` and `Requires wfplug-batt 1.3; found 1.13`, you have the current pair but an old v0.1.0 checker/package. Update the checkout and use the v0.2.0 **panel1.43** asset. Removing the checks from the old package would not update its incompatible panel API.

## Install a release

Download the `.deb` from [Releases](https://github.com/masterisk/uconsole-battery-percentage/releases), and clone this repository for the compatibility checker:

```sh
git clone https://github.com/masterisk/uconsole-battery-percentage.git
cd uconsole-battery-percentage
python3 check.py
```

For an existing checkout, first run `git pull --ff-only`. The checker prints the exact matching release filename, or returns a nonzero exit status for an unsupported combination.

Download that matching asset. From its download directory, preview the transaction. For the **1.43 / 1.13** pair:

```sh
apt-get -s install ./uconsole-battery-percentage_0.2.0+panel1.43_arm64.deb
```

Proceed only if the plan adds the enhancement without changing existing packages:

```sh
sudo apt install ./uconsole-battery-percentage_0.2.0+panel1.43_arm64.deb
```

For **1.13 / 1.3**, use the `+panel1.13` filename instead. Each binary refuses the other target's versions. The checker validates the panel API/architecture; the package preview also checks library dependencies. Updating an existing enhancement should upgrade only `uconsole-battery-percentage`.

Log out and back in to reload the panel. Installation does not restart your desktop automatically.

## Remove / restore

```sh
sudo apt remove uconsole-battery-percentage
```

Log out and back in again. The package uses a Debian `dpkg-divert` diversion, preserving the plugin file it replaced and restoring that file on removal. It refuses to take over a diversion owned by another package. If your original plugin was already customized, removal restores that prior customization.

The exact panel/plugin dependencies prevent keeping this binary alongside an incompatible update. A future panel upgrade may require removing this enhancement first. Do not force package dependencies or copy this library onto other versions.

## Build from source

Build as your normal user on a supported ARM64 system. The build script checks compatibility, uses the installed panel headers, and never installs or upgrades packages.

Required build tools/headers: `build-essential`, `meson`, `ninja-build`, `pkg-config`, `dpkg-dev`, `libgtkmm-3.0-dev`, `wf-panel-pi-dev` **matching your installed panel version**, `libgtk-layer-shell-dev`, and `libglm-dev`.

**Preview any dependency installation before approving it.** Header packages can pull in newer runtime or panel packages, even with apt's `--no-upgrade` option. Use an isolated matching build environment if the proposed transaction changes your desktop. The runtime `.deb` does not require development packages.

```sh
python3 build_deb.py
```

The build selects the matching source API automatically, uses separate build directories per target, and writes the version-labelled package to `dist/`. Native libraries are stripped and their runtime dependencies are generated with `dpkg-shlibdeps`.

If development headers are already extracted locally rather than installed, point `CFLAGS` and `CXXFLAGS` at their include directory before the first build. The installed `wf-panel-pi-dev` headers must still match the selected panel version.

## Future enhancement selector

`enhancement.json` contains this component's identity, supported version-pair targets, per-target artifact names, and package name. A future selector can call `python3 check.py --json`, read its `target` and `artifact` fields, and offer this component independently of [AIO Radio Controls](https://github.com/masterisk/uconsole-aio-controls).

The manifest is data; a selector should validate compatibility and preview package-manager changes before executing an install. There is no selector app in this repository yet.

## Development and licensing

```sh
python3 -m unittest discover -s tests -v
```

On a GTK build host with an accessible display, also exercise the actual drawing function without creating a visible window:

```sh
BATTERY_RENDER_TEST=1 python3 -m unittest discover -s tests -v
```

CI builds both exact pairs on native ARM64 in isolated Debian containers, checks the drawing function and panel-exported symbols, and installs/removes each generated package to verify restoration of the original plugin. These checks do not replace a hardware/desktop test on every uConsole image. The original legacy build was also tested on a CM4 uConsole.

Sources are based on Raspberry Pi `pplug-batt` 1.3 (legacy) and 1.13 (current). The combined plugin includes GPL-2.0-or-later battery-monitor code and BSD-3-Clause Raspberry Pi code; all original file notices are retained. See [NOTICE.md](NOTICE.md), [LICENSE](LICENSE), and [COPYING.BSD](COPYING.BSD). Source and build instructions accompany binary releases.
