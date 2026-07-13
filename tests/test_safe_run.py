import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).parents[1] / "scripts" / "safe_run.py"
spec = importlib.util.spec_from_file_location("safe_run", MODULE)
assert spec is not None and spec.loader is not None
safe_run = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = safe_run
spec.loader.exec_module(safe_run)


class SafeRunTests(unittest.TestCase):
    def run_case(self, command, max_log=4096):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = safe_run.run_guarded(
                command, out, timeout_seconds=5,
                max_log_bytes=max_log, min_free_bytes=0,
            )
            self.assertTrue((out / "result.json").exists())
            return result, (out / "stdout.txt").read_bytes(), (out / "stderr.txt").read_bytes()

    def test_success(self):
        result, stdout, _ = self.run_case([sys.executable, "-c", "print('SAFE_OK')"])
        self.assertEqual(result["stop_reason"], "completed")
        self.assertEqual(result["exit_code"], 0)
        self.assertIn(b"SAFE_OK", stdout)

    def test_memory_error_kills_process(self):
        result, _, stderr = self.run_case([
            sys.executable, "-c",
            "import sys,time; print('Metal: Insufficient Memory', file=sys.stderr, flush=True); time.sleep(30)",
        ])
        self.assertEqual(result["stop_reason"], "memory_error")
        self.assertIn(b"Insufficient Memory", stderr)

    def test_log_limit_kills_process_and_caps_output(self):
        result, stdout, _ = self.run_case([
            sys.executable, "-c",
            "import sys,time; print('x'*100000, flush=True); time.sleep(30)",
        ], max_log=1024)
        self.assertEqual(result["stop_reason"], "log_limit")
        self.assertLessEqual(len(stdout), 1024)

    def test_parse_swap_used_mib(self):
        text = "vm.swapusage: total = 5120.00M  used = 4530.56M  free = 589.44M  (encrypted)"
        self.assertEqual(safe_run.parse_swap_used_mib(text), 4530.56)
        self.assertIsNone(safe_run.parse_swap_used_mib("unavailable"))


if __name__ == "__main__":
    unittest.main()
