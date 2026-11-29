import unittest
import subprocess
import os
import runpy
import io
from types import SimpleNamespace
from unittest.mock import patch, mock_open
from contextlib import redirect_stdout, redirect_stderr

class TestMonitor(unittest.TestCase):

    # Test invalid disk threshold
    def test_invalid_disk_threshold(self):
        env = os.environ.copy()
        env["DISK_THRESHOLD"] = "150"

        result = subprocess.run(
            ["python3", "monitor.py"],
            env=env,
            capture_output=True,
            text=True
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "DISK_THRESHOLD must be an integer",
            result.stderr
        )

    # Test simulated high memory usage
    def test_memory_warning(self):
        fake_disk = SimpleNamespace(
            total=100,
            used=25,
            free=75
        )

        fake_memory = (
            "MemTotal: 8000000 kB\n"
            "MemAvailable: 800000 kB\n"
        )

        output = io.StringIO()

        with patch.dict(os.environ, {
            "DISK_THRESHOLD": "80",
            "MEMORY_THRESHOLD": "80"
        }):
            with patch("shutil.disk_usage", return_value=fake_disk):
                with patch("builtins.open", mock_open(read_data=fake_memory)):
                    with redirect_stdout(output):
                        with self.assertRaises(SystemExit) as result:
                            runpy.run_path("monitor.py")

        self.assertEqual(result.exception.code, 1)
        self.assertIn("OK: Disk usage is normal.", output.getvalue())
        self.assertIn("WARNING: Memory usage is high!", output.getvalue())
    # Test disk collection failure
    def test_disk_collection_failure(self):
        errors = io.StringIO()

        with patch.dict(os.environ, {
            "DISK_THRESHOLD": "80",
            "MEMORY_THRESHOLD": "80"
        }):
            with patch("shutil.disk_usage", side_effect=OSError("Simulated failure")):
                with redirect_stdout(io.StringIO()):
                    with redirect_stderr(errors):
                        with self.assertRaises(SystemExit) as result:
                            runpy.run_path("monitor.py")

        self.assertEqual(result.exception.code, 2)
        self.assertIn("ERROR: Unable to retrieve disk usage.", errors.getvalue())
# Test memory collection failure
    def test_memory_collection_failure(self):
        fake_disk = SimpleNamespace(
            total=100,
            used=25,
            free=75
        )

        output = io.StringIO()
        errors = io.StringIO()

        with patch.dict(os.environ, {
            "DISK_THRESHOLD": "80",
            "MEMORY_THRESHOLD": "80"
        }):
            with patch("shutil.disk_usage", return_value=fake_disk):
                with patch("builtins.open", side_effect=OSError("Simulated failure")):
                    with redirect_stdout(output):
                        with redirect_stderr(errors):
                            with self.assertRaises(SystemExit) as result:
                                runpy.run_path("monitor.py")

        self.assertEqual(result.exception.code, 2)
        self.assertIn("OK: Disk usage is normal.", output.getvalue())
        self.assertIn("ERROR: Unable to retrieve memory information.", errors.getvalue())
    # Test collection failure after a disk warning
    def test_error_priority(self):
        fake_disk = SimpleNamespace(
            total=100,
            used=90,
            free=10
        )

        output = io.StringIO()
        errors = io.StringIO()

        with patch.dict(os.environ, {
            "DISK_THRESHOLD": "80",
            "MEMORY_THRESHOLD": "80"
        }):
            with patch("shutil.disk_usage", return_value=fake_disk):
                with patch("builtins.open", side_effect=OSError("Simulated failure")):
                    with redirect_stdout(output):
                        with redirect_stderr(errors):
                            with self.assertRaises(SystemExit) as result:
                                runpy.run_path("monitor.py")

        self.assertEqual(result.exception.code, 2)
        self.assertIn("WARNING: Disk usage is high!", output.getvalue())
        self.assertIn("ERROR: Unable to retrieve memory information.", errors.getvalue())
    # Test disk threshold boundary
    def test_disk_threshold_boundary(self):
        fake_memory = (
            "MemTotal: 8000000 kB\n"
            "MemAvailable: 6000000 kB\n"
        )

        for usage, expected_code in [(79, 0), (80, 1), (81, 1)]:
            with self.subTest(usage=usage):
                fake_disk = SimpleNamespace(
                    total=100,
                    used=usage,
                    free=100 - usage
                )

                with patch.dict(os.environ, {
                    "DISK_THRESHOLD": "80",
                    "MEMORY_THRESHOLD": "80"
                }):
                    with patch("shutil.disk_usage", return_value=fake_disk):
                        with patch("builtins.open", mock_open(read_data=fake_memory)):
                            with redirect_stdout(io.StringIO()):
                                with self.assertRaises(SystemExit) as result:
                                    runpy.run_path("monitor.py")

                self.assertEqual(result.exception.code, expected_code)
    # Test deterministic healthy system
    def test_healthy_system(self):
        fake_disk = SimpleNamespace(
            total=100,
            used=25,
            free=75
        )

        fake_memory = (
            "MemTotal: 8000000 kB\n"
            "MemAvailable: 6000000 kB\n"
        )

        output = io.StringIO()
        errors = io.StringIO()

        with patch.dict(os.environ, {
            "DISK_THRESHOLD": "80",
            "MEMORY_THRESHOLD": "80"
        }):
            with patch("shutil.disk_usage", return_value=fake_disk):
                with patch("builtins.open", mock_open(read_data=fake_memory)):
                    with redirect_stdout(output):
                        with redirect_stderr(errors):
                            with self.assertRaises(SystemExit) as result:
                                runpy.run_path("monitor.py")

        self.assertEqual(result.exception.code, 0)
        self.assertIn("OK: Disk usage is normal.", output.getvalue())
        self.assertIn("OK: Memory usage is normal.", output.getvalue())
        self.assertEqual(errors.getvalue(), "")

    # Test simulated high disk usage
    def test_disk_warning(self):
        fake_disk = SimpleNamespace(
            total=100,
            used=90,
            free=10
        )

        fake_memory = (
            "MemTotal: 8000000 kB\n"
            "MemAvailable: 6000000 kB\n"
        )

        output = io.StringIO()

        with patch.dict(os.environ, {
            "DISK_THRESHOLD": "80",
            "MEMORY_THRESHOLD": "80"
        }):
            with patch("shutil.disk_usage", return_value=fake_disk):
                with patch("builtins.open", mock_open(read_data=fake_memory)):
                    with redirect_stdout(output):
                        with self.assertRaises(SystemExit) as result:
                            runpy.run_path("monitor.py")

        self.assertEqual(result.exception.code, 1)
        self.assertIn("WARNING: Disk usage is high!", output.getvalue())
        self.assertIn("OK: Memory usage is normal.", output.getvalue())
if __name__ == "__main__":
    unittest.main()
