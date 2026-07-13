import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE = Path(__file__).parents[1] / "scripts" / "qwen36_hermes.py"
spec = importlib.util.spec_from_file_location("qwen36_hermes", MODULE)
assert spec is not None and spec.loader is not None
launcher = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = launcher
spec.loader.exec_module(launcher)


class Qwen36HermesLauncherTests(unittest.TestCase):
    def test_profile_parser(self):
        self.assertEqual(launcher.requested_profile(["--profile", "qwen36", "chat"]), "qwen36")
        self.assertEqual(launcher.requested_profile(["-p", "qwen36"]), "qwen36")
        self.assertEqual(launcher.requested_profile(["--profile=qwen36"]), "qwen36")
        self.assertIsNone(launcher.requested_profile(["chat"]))

    def test_refuses_any_other_profile(self):
        with self.assertRaises(SystemExit):
            launcher.apply_qwen36_context_compat(["--profile", "default"])

    def test_patches_only_expected_contract(self):
        names = ("agent.model_metadata",) + launcher.PATCH_MODULES
        modules = {}
        for name in names:
            module = types.ModuleType(name)
            setattr(module, "MINIMUM_CONTEXT_LENGTH", launcher.EXPECTED_UPSTREAM_FLOOR)
            modules[name] = module
        with patch.dict(sys.modules, modules):
            launcher.apply_qwen36_context_compat(["--profile", "qwen36"])
        for module in modules.values():
            self.assertEqual(
                getattr(module, "MINIMUM_CONTEXT_LENGTH"),
                launcher.QWEN36_MEASURED_CONTEXT,
            )

    def test_fails_closed_when_upstream_floor_changes(self):
        metadata = types.ModuleType("agent.model_metadata")
        setattr(metadata, "MINIMUM_CONTEXT_LENGTH", 32_000)
        with patch.dict(sys.modules, {"agent.model_metadata": metadata}):
            with self.assertRaises(SystemExit) as caught:
                launcher.apply_qwen36_context_compat(["--profile", "qwen36"])
        self.assertIn("contract changed", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
