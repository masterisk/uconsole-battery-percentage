#!/bin/sh
# Run only in the isolated Debian ARM64 CI container, never on a user's desktop.
set -eu
case "$1:$2" in
  1.13:1.3) target=panel1.13 ;;
  1.43:1.13) target=panel1.43 ;;
  *) echo 'Unsupported build target' >&2; exit 1 ;;
esac
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends ca-certificates curl
# The standalone legacy public key has an obsolete SHA-1 binding. The official
# archive-keyring package contains its refreshed binding; keep verification on.
curl --fail --retry 3 -L 'https://archive.raspberrypi.com/debian/pool/main/r/raspberrypi-archive-keyring/raspberrypi-archive-keyring_2025.1+rpt1_all.deb' -o /tmp/raspberrypi-keyring.deb
dpkg -i /tmp/raspberrypi-keyring.deb
printf '%s\n' 'deb [signed-by=/usr/share/keyrings/raspberrypi-archive-keyring.gpg] https://archive.raspberrypi.com/debian/ trixie main' > /etc/apt/sources.list.d/raspberrypi-build.list
apt-get update
apt-get install -y --no-install-recommends build-essential meson ninja-build pkg-config dpkg-dev libgtkmm-3.0-dev libgtk-layer-shell-dev libglm-dev xvfb xauth fonts-dejavu-core
mkdir -p /tmp/panel-packages
base=https://archive.raspberrypi.com/debian/pool/main
curl --fail --retry 3 -L "$base/w/wf-panel-pi/wf-panel-pi_${1}_arm64.deb" -o /tmp/panel-packages/panel.deb
curl --fail --retry 3 -L "$base/w/wf-panel-pi/wf-panel-pi-dev_${1}_arm64.deb" -o /tmp/panel-packages/panel-dev.deb
curl --fail --retry 3 -L "$base/p/pplug-batt/wfplug-batt_${2}_arm64.deb" -o /tmp/panel-packages/battery.deb
apt-get install -y /tmp/panel-packages/panel.deb /tmp/panel-packages/panel-dev.deb /tmp/panel-packages/battery.deb
python3 check.py --json
xvfb-run -a env BATTERY_RENDER_TEST=1 python3 -m unittest discover -s tests -v
python3 build_deb.py
artifact=$(python3 -c 'from check import compatibility; print(compatibility()["artifact"])')
python3 .github/scripts/verify_plugin.py "build/$target/libbatt.so"
plugin=/usr/lib/aarch64-linux-gnu/wf-panel-pi/libbatt.so
cp "$plugin" /tmp/original-battery-plugin.so
apt-get -s install "./dist/$artifact" | tee /tmp/enhancement-install-plan.txt
grep -q '0 upgraded, 1 newly installed, 0 to remove' /tmp/enhancement-install-plan.txt
apt-get install -y "./dist/$artifact"
python3 .github/scripts/verify_plugin.py "$plugin"
dpkg --remove uconsole-battery-percentage
cmp "$plugin" /tmp/original-battery-plugin.so
test -z "$(dpkg-divert --listpackage "$plugin")"
echo "PASS: $target build, ABI, package install/removal, and original-plugin restoration."
