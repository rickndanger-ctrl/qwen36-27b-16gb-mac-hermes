import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).parents[1] / "scripts" / "grade_bugfix.py"
spec = importlib.util.spec_from_file_location("grade_bugfix", MODULE)
assert spec is not None and spec.loader is not None
grader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = grader
spec.loader.exec_module(grader)


class BugfixGraderTests(unittest.TestCase):
    def grade_text(self, response: str):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "stdout.txt"
            path.write_text("banner\n> prompt\n" + response + "\n[ Prompt: 1 t/s ]\n")
            return grader.grade(path)

    def test_correct_plain_code_passes_semantics_and_format(self):
        result = self.grade_text(
            "def mean(values):\n"
            "    if not values:\n"
            "        return 0.0\n"
            "    return sum(values) / len(values)"
        )
        self.assertTrue(result["semantic_pass"])
        self.assertTrue(result["strict_format_pass"])

    def test_markdown_code_passes_semantics_but_fails_format(self):
        result = self.grade_text(
            "```python\ndef mean(values):\n"
            "    return 0.0 if not values else sum(values) / len(values)\n```"
        )
        self.assertTrue(result["semantic_pass"])
        self.assertFalse(result["strict_format_pass"])


if __name__ == "__main__":
    unittest.main()
