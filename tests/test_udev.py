"""Check packaged uaccess grants against the compiled receiver table."""

from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEVICE = re.compile(
    r'SUBSYSTEM=="hidraw",\s*ATTRS\{idVendor\}=="([0-9a-f]{4})",\s*'
    r'ATTRS\{idProduct\}=="([0-9a-f]{4}(?:\|[0-9a-f]{4})*)",\s*'
    r'ENV\{(\.\w+)\}="1"'
)
ACCESS = re.compile(
    r'ENV\{(\.\w+)\}=="1",\s*ATTRS\{bInterfaceNumber\}=="([0-9a-f]{2})",\s*'
    r'TAG\+="uaccess"'
)


class UdevTests(unittest.TestCase):
    def test_packaged_management_interfaces(self):
        output = subprocess.check_output(
            [ROOT / "build/list_receiver_interfaces"], text=True
        )
        expected = output.splitlines()
        self.assertTrue(expected)
        for path in [
            ROOT / "udev/70-dell-rf.rules",
            ROOT / "debian/dell-rf.udev",
        ]:
            with self.subTest(path=path):
                devices = {}
                granted = set()
                for line in path.read_text().splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if match := DEVICE.fullmatch(line):
                        vendor, products, marker = match.groups()
                        devices.setdefault(marker, set()).update(
                            f"{vendor}:{pid}" for pid in products.split("|")
                        )
                    else:
                        match = ACCESS.fullmatch(line)
                        self.assertIsNotNone(
                            match, f"Unexpected udev rule: {line}"
                        )
                        marker, interface = match.groups()
                        self.assertIn(marker, devices)
                        granted.update(
                            f"{device}/{interface}"
                            for device in devices[marker]
                        )
                self.assertCountEqual(granted, expected)
