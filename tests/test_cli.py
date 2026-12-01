import subprocess
import sys
import unittest


class CliTests(unittest.TestCase):
    def test_elliptic_scenario_reports_diagnostics(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "space_mission_simulator", "elliptic", "--steps", "512"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("Synthetic elliptic orbit", result.stdout)
        self.assertIn("512 fixed steps", result.stdout)
        self.assertIn("Position error after one analytical period", result.stdout)
        self.assertIn("Peak absolute specific energy error", result.stdout)
        self.assertIn("Peak absolute specific angular momentum error", result.stdout)

    def test_rejects_step_count_outside_supported_range(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "space_mission_simulator", "--steps", "0"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("--steps must be between", result.stderr)
