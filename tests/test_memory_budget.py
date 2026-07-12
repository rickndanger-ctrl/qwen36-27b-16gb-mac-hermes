import importlib.util
import sys
import unittest
from pathlib import Path

MODULE = Path(__file__).parents[1] / "scripts" / "memory_budget.py"
spec = importlib.util.spec_from_file_location("memory_budget", MODULE)
assert spec is not None
assert spec.loader is not None
mb = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mb
spec.loader.exec_module(mb)


class MemoryBudgetTests(unittest.TestCase):
    def test_theoretical_weight_sizes(self):
        self.assertEqual(round(mb.theoretical_weight_gib(26_900_000_000, 4), 3), 12.526)
        self.assertEqual(round(mb.theoretical_weight_gib(26_900_000_000, 3), 3), 9.395)

    def test_default_budget_reserves_non_weight_memory(self):
        budget = mb.default_budget()
        self.assertEqual(budget.os_headroom_gib, 2.5)
        self.assertEqual(round(budget.max_weight_gib, 3), 11.55)

    def test_known_q3_candidates_are_distinguished(self):
        report = mb.build_report()
        self.assertFalse(report["planning_fit_before_measurement"]["gguf_Q3_K_M"])
        self.assertTrue(report["planning_fit_before_measurement"]["gguf_Q3_K_S"])
        self.assertTrue(report["planning_fit_before_measurement"]["gguf_UD_IQ3_XXS"])
        self.assertLess(
            report["known_file_gib"]["gguf_UD_IQ3_XXS"],
            report["known_file_gib"]["gguf_Q3_K_S"],
        )

    def test_invalid_inputs_fail(self):
        with self.assertRaises(ValueError):
            mb.theoretical_weight_gib(0, 4)


if __name__ == "__main__":
    unittest.main()
