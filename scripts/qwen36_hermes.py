#!/usr/bin/env python3
"""Profile-local Hermes launcher for the measured 8K Qwen36 runtime.

This does not edit Hermes core. It lowers the startup context floor only inside
this process and only when invoked with --profile qwen36 / -p qwen36.
"""
from __future__ import annotations

import importlib
import sys

EXPECTED_UPSTREAM_FLOOR = 64_000
QWEN36_MEASURED_CONTEXT = 8_192
PATCH_MODULES = (
    "agent.agent_init",
    "agent.conversation_loop",
    "agent.conversation_compression",
    "agent.auxiliary_client",
)


def requested_profile(argv: list[str]) -> str | None:
    for index, arg in enumerate(argv):
        if arg in ("--profile", "-p") and index + 1 < len(argv):
            return argv[index + 1]
        if arg.startswith("--profile="):
            return arg.split("=", 1)[1]
    return None


def apply_qwen36_context_compat(argv: list[str]) -> None:
    profile = requested_profile(argv)
    if profile != "qwen36":
        raise SystemExit(
            "qwen36_hermes.py is restricted to --profile qwen36; "
            "shared/default Hermes profiles are intentionally unsupported."
        )

    metadata = importlib.import_module("agent.model_metadata")
    current = getattr(metadata, "MINIMUM_CONTEXT_LENGTH", None)
    if current != EXPECTED_UPSTREAM_FLOOR:
        raise SystemExit(
            f"Hermes context-floor contract changed: expected "
            f"{EXPECTED_UPSTREAM_FLOOR}, found {current!r}. Refusing unsafe patch."
        )
    setattr(metadata, "MINIMUM_CONTEXT_LENGTH", QWEN36_MEASURED_CONTEXT)

    for module_name in PATCH_MODULES:
        module = importlib.import_module(module_name)
        if hasattr(module, "MINIMUM_CONTEXT_LENGTH"):
            setattr(module, "MINIMUM_CONTEXT_LENGTH", QWEN36_MEASURED_CONTEXT)


def main() -> int:
    apply_qwen36_context_compat(sys.argv[1:])
    hermes_main = getattr(importlib.import_module("hermes_cli.main"), "main")
    return int(hermes_main() or 0)


if __name__ == "__main__":
    raise SystemExit(main())
