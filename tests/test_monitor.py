"""Tests für src/debian-monitor.py ohne LincStation-Hardware (Linux)."""
import importlib.util
import os
import stat
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("monitor", ROOT / "src/debian-monitor.py")
monitor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor)

failed = 0


def check(name, got, expected):
    global failed
    if got == expected:
        print(f"ok   {name}")
    else:
        print(f"FAIL {name}: erwartet {expected!r}, erhalten {got!r}")
        failed = 1


# Nachgebautes smartctl: schlafende SATA-Platte, gesunde NVMe, defekte SATA-Platte
fake = tempfile.mkdtemp()
log = Path(fake) / "calls.log"
script = Path(fake) / "smartctl"
script.write_text(f"""#!/bin/sh
printf '%s\n' "$*" >> {log}
case "$*" in
  *"-n standby"*/dev/sda) echo "Device is in STANDBY mode, exit(2)"; exit 2 ;;
  */dev/sdb) echo "SMART overall-health self-assessment test result: FAILED!"; exit 8 ;;
  *) echo "SMART overall-health self-assessment test result: PASSED"; exit 0 ;;
esac
""")
script.chmod(script.stat().st_mode | stat.S_IEXEC)
os.environ["PATH"] = fake + os.pathsep + os.environ["PATH"]

check("schlafende SATA-Platte -> kein neuer Wert", monitor.smart_health("/dev/sda"), None)
check("defekte SATA-Platte -> False", monitor.smart_health("/dev/sdb"), False)
check("gesunde NVMe -> True", monitor.smart_health("/dev/nvme0n1"), True)
calls = log.read_text().splitlines()
check("SATA mit -n standby", calls[0], "-n standby -H /dev/sda")
check("NVMe ohne -n standby", calls[2], "-H /dev/nvme0n1")

before = {"cpu": (100, 1000), "cpu0": (50, 500), "cpu1": (50, 500)}
after = {"cpu": (150, 2000), "cpu0": (100, 1000), "cpu1": (50, 1000)}
usage = monitor.cpu_usage(before, after)
check("CPU gesamt", usage["total"], 95.0)
check("CPU je Kern", usage["cores"], [90.0, 100.0])

check("Speicherwerte vorhanden", sorted(monitor.memory_usage()), ["free", "total", "used"])
sys.exit(failed)
