import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class ReleaseHygieneTests(unittest.TestCase):
    def test_public_files_do_not_contain_personal_home_path(self):
        offenders = []
        for path in ROOT.rglob("*"):
            if not path.is_file() or ".git" in path.parts:
                continue
            if path.suffix in {".pyc", ".gguf", ".safetensors", ".bin"}:
                continue
            try:
                text = path.read_text(errors="ignore")
            except OSError:
                continue
            personal_home = "/Users/" + "richard" + "holguin"
            if personal_home in text:
                offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [])

    def test_launchd_template_is_portable(self):
        text = (ROOT / "launchd/ai.terrorbot.qwen36-server.plist").read_text()
        self.assertEqual(text.count("__HOME__"), 2)
        self.assertNotIn("/Users/", text)

        gateway = (ROOT / "launchd/ai.hermes.gateway-qwen36.plist").read_text()
        self.assertGreaterEqual(gateway.count("__HOME__"), 6)
        self.assertNotIn("/Users/", gateway)
        self.assertIn("qwen36_hermes.py", gateway)
        self.assertNotIn("<string>hermes_cli.main</string>", gateway)

    def test_wrappers_forward_all_arguments(self):
        for name in ("qwen36-file", "qwen36-terminal", "qwen36-server"):
            text = (ROOT / "scripts" / name).read_text()
            self.assertIn('"$@"', text, name)

    def test_model_hash_is_pinned_in_installer(self):
        text = (ROOT / "scripts/install-qwen36.sh").read_text()
        self.assertIn(
            "24dfb0786e3b6b32e16082816a8245f4cf2fbaea71345062943c4323763ce5c6",
            text,
        )

    def test_installer_preserves_and_bounds_telegram(self):
        text = (ROOT / "scripts/install-qwen36.sh").read_text()
        self.assertIn('telegram.setdefault("enabled",False)', text)
        self.assertIn("tools disable --platform telegram", text)
        self.assertIn("ai.hermes.gateway-qwen36", text)


if __name__ == "__main__":
    unittest.main()
