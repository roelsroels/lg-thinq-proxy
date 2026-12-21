import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "optional" / "arp-monitor.sh"


class MonitorTests(unittest.TestCase):
    def run_monitor(self, output="", status=0, mac="02:00:00:00:00:02"):
        with tempfile.TemporaryDirectory() as directory:
            ssh = Path(directory) / "ssh"
            ssh.write_text(
                '#!/bin/sh\ncat > "$CAPTURE"\nprintf "%s" "$MOCK_OUTPUT"\nexit "$MOCK_STATUS"\n'
            )
            ssh.chmod(0o755)
            capture = Path(directory) / "capture"
            env = dict(os.environ, PATH=directory + ":" + os.environ["PATH"],
                       CAPTURE=str(capture), MOCK_OUTPUT=output, MOCK_STATUS=str(status))
            result = subprocess.run(
                ["bash", str(SCRIPT), "gatewayadmin", "192.168.10.1",
                 "192.168.20.50", mac, "br20"],
                env=env, capture_output=True, text=True, timeout=5,
            )
            return result, capture.read_text() if capture.exists() else ""

    def test_correct_entry_silent(self):
        result, command = self.run_monitor()
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("192.168.20.50 lladdr 02:00:00:00:00:02 PERMANENT", command)
        self.assertIn("nud permanent dev br20", command)

    def test_restoration_report(self):
        result, _ = self.run_monitor("192.168.20.50 lladdr 02:00:00:00:00:02 PERMANENT")
        self.assertEqual(result.returncode, 0)
        self.assertIn("INFO: ARP monitor:", result.stdout)

    def test_ssh_failure(self):
        result, _ = self.run_monitor("connection failed", 255)
        self.assertEqual(result.returncode, 1)
        self.assertIn("connection failed", result.stderr)

    def test_invalid_mac(self):
        result, command = self.run_monitor(mac="invalid")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(command, "")


if __name__ == "__main__":
    unittest.main()
