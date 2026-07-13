#!/usr/bin/env python3
"""Download or verify the pinned Qwen3.6-27B UD-IQ2_M artifact."""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
from pathlib import Path

REPO = "unsloth/Qwen3.6-27B-GGUF"
REVISION = "82d411acf4a06cfb8d9b073a5211bf410bfc29bf"
FILENAME = "Qwen3.6-27B-UD-IQ2_M.gguf"
EXPECTED_BYTES = 10_846_136_544
EXPECTED_SHA256 = "24dfb0786e3b6b32e16082816a8245f4cf2fbaea71345062943c4323763ce5c6"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(path: Path) -> None:
    size = path.stat().st_size
    digest = sha256(path)
    if size != EXPECTED_BYTES or digest != EXPECTED_SHA256:
        raise SystemExit(
            f"verification failed: bytes={size} sha256={digest}; "
            f"expected bytes={EXPECTED_BYTES} sha256={EXPECTED_SHA256}"
        )
    print(f"QWEN36_MODEL_OK path={path} bytes={size} sha256={digest}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.home() / "Models/Qwen-Compression-Lab",
    )
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    target = (
        args.root
        / "candidates/unsloth-Qwen3.6-27B-GGUF-82d411ac"
        / FILENAME
    )

    if target.exists():
        verify(target)
        return
    if args.verify_only:
        raise SystemExit(f"model not found: {target}")

    try:
        from huggingface_hub import hf_hub_download
    except ImportError as exc:
        raise SystemExit("install huggingface_hub before downloading") from exc

    cached = Path(hf_hub_download(repo_id=REPO, filename=FILENAME, revision=REVISION))
    verify(cached)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(cached, target)
    except OSError:
        shutil.copy2(cached, target)
    target.chmod(0o444)
    verify(target)


if __name__ == "__main__":
    main()
