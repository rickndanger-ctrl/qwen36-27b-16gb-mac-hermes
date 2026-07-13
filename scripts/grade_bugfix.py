#!/usr/bin/env python3
"""Grade the deterministic mean() bug-fix benchmark from a guarded llama-cli run."""
from __future__ import annotations
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path


def extract_answer(stdout: str) -> str:
    response = stdout.rsplit("\n> ", 1)[-1]
    response = response.split("\n[ Prompt:", 1)[0]
    lines = response.splitlines()
    return "\n".join(lines[1:]).strip()


def grade(stdout_path: Path) -> dict:
    answer = extract_answer(stdout_path.read_text(errors="replace"))
    strict = not answer.startswith("```")
    code = re.sub(r"^```(?:python)?\s*|\s*```$", "", answer, flags=re.S).strip() + "\n"
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "calc.py").write_text(code)
        (root / "test_calc.py").write_text(
            "import unittest\n"
            "from calc import mean\n\n"
            "class MeanTests(unittest.TestCase):\n"
            "    def test_normal(self):\n"
            "        self.assertEqual(mean([2, 4, 6]), 4.0)\n\n"
            "    def test_empty(self):\n"
            "        self.assertEqual(mean([]), 0.0)\n"
        )
        run = subprocess.run(
            ["python3", "-m", "unittest", "-v"], cwd=root,
            text=True, capture_output=True,
        )
    return {
        "answer": answer,
        "semantic_pass": run.returncode == 0,
        "strict_format_pass": strict,
        "test_output": run.stdout + run.stderr,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("stdout", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = grade(args.stdout)
    text = json.dumps(result, indent=2) + "\n"
    print(text, end="")
    if args.output:
        args.output.write_text(text)
    return 0 if result["semantic_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
