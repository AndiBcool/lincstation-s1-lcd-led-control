# LincStation S1 LCD Display & LED Control for Debian 12 and OpenMediaVault (OMV)

[![Checks](https://github.com/AndiBcool/lincstation-s1-lcd-led-control/actions/workflows/check.yml/badge.svg)](https://github.com/AndiBcool/lincstation-s1-lcd-led-control/actions/workflows/check.yml) [![Release](https://img.shields.io/github/v/release/AndiBcool/lincstation-s1-lcd-led-control?include_prereleases&label=release)](https://github.com/AndiBcool/lincstation-s1-lcd-led-control/releases) [![License: GPL-3.0](https://img.shields.io/github/license/AndiBcool/lincstation-s1-lcd-led-control)](LICENSE) ![Tested on](https://img.shields.io/badge/tested%20on-Debian%20%2F%20OpenMediaVault-a80030)

**Switched your LincStation S1 from Unraid to Debian or OpenMediaVault and now the front LCD keeps restarting and the drive LEDs stay dark?** This project brings back the **original LCD pages, drive LEDs and network LED** – using a small Python system monitor and the original display program, without flashing any firmware.

**English** · [Deutsch](docs/README.de.md) · [Install](#installation-on-a-new-lincstation-s1-debian-12--openmediavault) · [Get `serialtest`](#obtain-the-original-vendor-serialtest) · [Releases](https://github.com/AndiBcool/lincstation-s1-lcd-led-control/releases)

<p align="center">
  <img src="docs/images/lcd-pages.jpg" alt="LincStation S1 front LCD and status LEDs working on Debian 12 with OpenMediaVault: product info, system status, disk summary and network status" width="820"><br>
  <sub>The four LCD pages and the status LEDs below them on our S1 with Debian 12 / OpenMediaVault. LAN, SSD1, SSD2, HDD1 and HDD2 are lit; bays HDD3 and HDD4 are empty. Serial number and IP address are pixelated.</sub>
</p>

| | |
|---|---|
| 📟 **Front LCD** | all four original pages: CPU, RAM, network, disks and temperatures |
| 💡 **Drive & network LEDs** | driven by the original controller, as under Unraid |
| 🩺 **SMART health** | checked every 5 minutes, without waking sleeping SATA disks |
| 🔁 **Starts on boot** | two systemd services; survives reboots |
| 🔒 **Private by design** | your BIOS serial number is read locally and never stored in the repository |

> **Unofficial community project, not affiliated with LincPlus.** **Beta:** works on our S1 with Debian 12 / OpenMediaVault, including after reboot; a fresh installation on a second machine has not been tested yet.

## Why this is needed

On our LincStation S1 NAS, replacing the vendor-supplied Unraid installation with Debian Linux caused the LCD to restart repeatedly while the drive LEDs remained off. This open-source project uses a **Python system monitor** to supply CPU, memory, network, disk and temperature metrics to the original vendor executable `serialtest`, restoring the display and LED functions without flashing display firmware.

## Confirmed working setup — LincStation S1 on Debian / OMV

- LincStation S1 running Debian 12 and OpenMediaVault (one tested machine)
- Four original LCD pages, drive LEDs and network LED
- CPU usage and frequency, RAM, network/IP/throughput
- Disk temperatures, SMART health and other temperature readings
- Automatic local detection of each machine's own BIOS serial number
- Two systemd services configured to start on boot

Hardware revisions, interface names and physical disk mappings may differ on other systems.

## Compatibility with other Linux and NAS operating systems

This project was developed and tested on a **LincStation S1 running Debian 12 with OpenMediaVault (OMV)**.

Other Linux-based operating systems and NAS platforms, including **Ubuntu Server**, **TrueNAS SCALE** and other **Debian-based distributions**, might be able to use this solution as-is or as a starting point with minor adaptations. The Python monitor, LCD communication and systemd services may be reusable, but installation scripts, dependencies, device paths or system configuration could require changes.

**These operating systems have not been tested, and compatibility is not confirmed.** The project should not be considered a ready-to-install solution for these platforms. Feedback and contributions from users testing other Linux-based NAS systems are welcome.

## How the LCD display and LED control work

`src/debian-monitor.py` writes metrics to `/run/lincstation/state.json`. The compatibility symlink `/var/unraid-systemMonitor/state.json` lets the original `serialtest` read those metrics. On the tested machine, the display controller communicates over `/dev/ttyS0` at 9600 baud.

The original vendor `monitor` executable is **not required** because our Python monitor replaces it. No display firmware is flashed.

## Obtain the original vendor `serialtest`

The vendor executable is **not distributed** through this GitHub repository. Download the [official LincStation S1 recovery package (Google Drive)](https://drive.google.com/file/d/1cnAWnFPu-5ryIhjftFlg71YqRRDEZJa-/view?usp=sharing).

Package filename: `LincStation S1-unRAIDServer-0.99.16-6.12.15-20250520-171132.zip`

**Vendor package layout:**

```text
LincStation S1 ... .zip
└── 7321-unRAIDServer-...
    └── UNRAID.iso
        └── config/
            ├── serial/
            │   ├── serialtest
            │   └── test.sh
            └── pkg/
                └── i2c-tools-4.1-x86_64-1_slonly.txz
```

On Debian, **do not install** the Unraid `.txz` package. Our installer uses Debian APT to install `i2c-tools` and loads the `i2c-dev` kernel module.

## Installation on a new LincStation S1 (Debian 12 / OpenMediaVault)

**Before starting:** Install Debian 12 / OpenMediaVault. Confirm `/dev/ttyS0` exists and is not in use by another service. Run these commands from the root directory of the downloaded GitHub repository.

**1. Install prerequisites:**

```bash
sudo apt update
sudo apt install python3 smartmontools util-linux kmod unzip p7zip-full
```

**2. Download the official S1 ZIP** and copy it to your Debian S1. You do not need to manually unpack the ISO.

**3. Extract `serialtest`:**

```bash
sudo bash scripts/extract-vendor.sh "/path/to/LincStation S1-unRAIDServer-0.99.16-6.12.15-20250520-171132.zip"
```

The script searches for `serialtest` inside the ISO and places it at `/root/lincstation-test/serialtest`. It checks the executable and will not overwrite an existing copy. **Extraction has not yet been tested against the full vendor ZIP.** Alternatively, manually place a lawfully obtained `serialtest` at that path and make it executable with `chmod 755`.

**4. Install the project:**

```bash
sudo bash scripts/install.sh
```

If needed, the installer installs `i2c-tools` through Debian APT, loads `i2c-dev`, and configures the module to load at boot. It copies the project files and service units, but **does not start them yet**. It refuses to overwrite an installation while either LincStation service is active.

**5. Configure hardware mapping:**

```bash
sudo python3 scripts/configure.py
```

Review detected disks and network interfaces carefully. Physical bay mapping requires confirmation: `/dev/sda` is not guaranteed to be bay 1 on another machine. Review `/root/lincstation-test/hardware-map.json` and `/root/lincstation-test/state-template.json`.

**6. Enable services only after reviewing the configuration:**

```bash
sudo systemctl enable --now lincstation-monitor.service lincstation-display.service
```

**7. Verify operation:**

```bash
systemctl status lincstation-monitor.service lincstation-display.service
```

Also inspect `/run/lincstation/state.json`, the LCD pages, and the disk/network LEDs.

**Important:** Unraid instructions such as `installpkg`, editing `/boot/config/go`, or launching `test.sh` do not apply to Debian. Do not install the Unraid I²C `.txz` on Debian.

## Protect an existing installation

Do **not** rerun the installer on a working S1 without reviewing it first. `bash scripts/backup.sh` creates a local backup. Backups can contain private settings and vendor binaries and must not be uploaded publicly.

`bash scripts/uninstall.sh` can remove the installed services while preserving files under `/root/lincstation-test` as a safety copy. Review the script before uninstalling.

### Update only the monitor

To load a newer `debian-monitor.py` on a running S1 (mapping, template and services stay as they are):

```bash
sudo bash scripts/backup.sh
sudo install -m 0644 src/debian-monitor.py /root/lincstation-test/debian-monitor.py
sudo python3 -m py_compile /root/lincstation-test/debian-monitor.py
sudo systemctl restart lincstation-monitor.service
```

The display keeps running; it reads the next `state.json` as soon as the monitor writes it.

## Repository structure

```text
lincstation-s1-lcd-led-control/
├── README.md
├── LICENSE
├── NOTICE.md
├── SECURITY.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── RELEASE_CHECKLIST.md
├── .gitignore
├── .gitattributes
├── .github/
│   ├── workflows/check.yml
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── docs/
│   └── README.de.md
├── src/
│   └── debian-monitor.py
├── config/
│   └── state-template.json
├── scripts/
│   ├── extract-vendor.sh
│   ├── install.sh
│   ├── configure.py
│   ├── backup.sh
│   └── uninstall.sh
└── systemd/
    ├── lincstation-monitor.service
    ├── lincstation-display.service
    └── quiet.conf
```

## Privacy

The published example JSON contains `UNKNOWN`, not a real serial number. The Python monitor reads each machine's **own** BIOS serial from `/sys/class/dmi/id/product_serial` at runtime. Never upload `/run/lincstation/state.json`, private logs, backups or vendor executables without redistribution permission.

## Known limitations and hardware compatibility

- Tested bay mapping: slots 5/6 NVMe and slots 1/2 SATA. Device names may differ across machines or boots.
- Disk and network mapping is not universal; SMART output varies by drive.
- The physical location of the `acpitz` temperature sensor is not confirmed.
- The LCD shows `FW 30.17`, but its interpretation as controller firmware has not been independently verified. `serialtest -v` reports `V22.22`.
- The vendor bundles I²C tooling; a direct dependency of `serialtest` on these tools has not been separately demonstrated.
- Full fresh installation, including ZIP/ISO extraction, has not been tested on another machine.
- The 5-minute SMART check no longer wakes sleeping SATA disks (`smartctl -n standby`). Whether reading disk temperatures through the `drivetemp` driver wakes them on the S1 has not been checked.
- Ubuntu Server, TrueNAS SCALE and other Linux-based NAS operating systems have not been tested; adaptation may be required.

## Licensing and vendor rights

Do not redistribute the original `serialtest` or `monitor` executables in a public repository without appropriate permission. A public vendor download link does not itself grant redistribution rights.

## License

This project is licensed under the GNU General Public License v3.0 (GPL-3.0). See the [LICENSE](LICENSE) file for details.

The original LincStation firmware and proprietary utilities, including `serialtest`, are not part of this project's GPL license and are not redistributed in this repository.

## Related projects

[LincStation N1 LED Control](https://github.com/AndiBcool/lincstation-n1-led-control) — separate project for the LincStation N1. **N1 and S1 executables and installation instructions are not interchangeable.**
