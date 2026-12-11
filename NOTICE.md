# Source and license notices

Upstream: https://github.com/raspberrypi-ui/pplug-batt/

Snapshot: `pplug-batt_1.3.tar.xz`, retrieved from https://archive.raspberrypi.com/debian/pool/main/p/pplug-batt/pplug-batt_1.3.tar.xz

Original archive SHA-256: `e5ae7c87d806daed2526c06f5ab11edbf8f4a3407c7841403ecf028c97e9353a`.

The `src/` files retain their upstream authorship and license headers. Raspberry Pi's `batt.c`, `batt.h`, `batt.cpp`, and `batt.hpp` use BSD-3-Clause. The inherited `batt_sys.c` and `batt_sys.h` use GPL-2.0-or-later; their authors are listed in those files. This distribution includes the GPL-2 license text and the Raspberry Pi BSD notice. The combined library is distributed under GPL-2.0-or-later with the BSD notices preserved.

Changes by masterisk, 2026: numeric capacity drawn beside the battery icon using Pango and GTK theme rendering; drawing-surface cleanup; build and Debian packaging scripts; compatibility checks and tests. New project code is GPL-2.0-or-later. Functional upstream source changes are limited to `src/batt.c`, with whitespace cleanup in `src/batt.h`; the package reuses the installed plugin's images and translations. No endorsement by Raspberry Pi or ClockworkPi is implied.
