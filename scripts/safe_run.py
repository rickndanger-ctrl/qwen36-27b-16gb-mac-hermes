#!/usr/bin/env python3
"""Run one model experiment with bounded logs, timeout, disk and OOM guards."""
from __future__ import annotations

import argparse
import json
import os
import re
import selectors
import shutil
import signal
import subprocess
import time
from pathlib import Path

OOM_PATTERNS = re.compile(
    rb"insufficient memory|out of memory|ggml_metal.*error state|failed to compute graph",
    re.IGNORECASE,
)


def command_output(command: list[str]) -> str:
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception as exc:
        return f"unavailable: {type(exc).__name__}"


def parse_swap_used_mib(text: str) -> float | None:
    """Extract macOS vm.swapusage used MiB, or None when unavailable."""
    match = re.search(r"used\s*=\s*([0-9.]+)M", text)
    return float(match.group(1)) if match else None


def terminate_group(process: subprocess.Popen[bytes]) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=5)
    except (ProcessLookupError, subprocess.TimeoutExpired):
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass


def run_guarded(
    command: list[str], outdir: Path, timeout_seconds: int,
    max_log_bytes: int, min_free_bytes: int,
    max_swap_growth_mib: int = 0,
) -> dict:
    outdir.mkdir(parents=True, exist_ok=True)
    before_swap = command_output(["sysctl", "vm.swapusage"])
    before_swap_used = parse_swap_used_mib(before_swap)
    before_pressure = command_output(["memory_pressure"])
    start = time.monotonic()
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    selector = selectors.DefaultSelector()
    assert process.stdout is not None and process.stderr is not None
    selector.register(process.stdout, selectors.EVENT_READ, "stdout")
    selector.register(process.stderr, selectors.EVENT_READ, "stderr")
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    peak_rss_kib = 0
    stop_reason = None

    while process.poll() is None:
        elapsed = time.monotonic() - start
        if elapsed >= timeout_seconds:
            stop_reason = "timeout"
            terminate_group(process)
            break
        if shutil.disk_usage(outdir).free < min_free_bytes:
            stop_reason = "disk_guard"
            terminate_group(process)
            break
        if max_swap_growth_mib and before_swap_used is not None:
            current_swap = parse_swap_used_mib(command_output(["sysctl", "vm.swapusage"]))
            if current_swap is not None and current_swap - before_swap_used > max_swap_growth_mib:
                stop_reason = "swap_guard"
                terminate_group(process)
                break
        try:
            rss = subprocess.run(
                ["ps", "-o", "rss=", "-p", str(process.pid)],
                capture_output=True, text=True, timeout=2,
            ).stdout.strip()
            if rss:
                peak_rss_kib = max(peak_rss_kib, int(rss.split()[0]))
        except (ValueError, subprocess.TimeoutExpired):
            pass
        for key, _ in selector.select(timeout=0.25):
            chunk = os.read(key.fd, 65536)
            if not chunk:
                try:
                    selector.unregister(key.fileobj)
                except Exception:
                    pass
                continue
            name = key.data
            remaining = max_log_bytes - len(buffers[name])
            if remaining > 0:
                buffers[name].extend(chunk[:remaining])
            if OOM_PATTERNS.search(chunk):
                stop_reason = "memory_error"
                terminate_group(process)
                break
            if len(chunk) > remaining:
                stop_reason = "log_limit"
                terminate_group(process)
                break
        if stop_reason:
            break

    for stream, name in ((process.stdout, "stdout"), (process.stderr, "stderr")):
        try:
            chunk = stream.read() or b""
            remaining = max_log_bytes - len(buffers[name])
            buffers[name].extend(chunk[:max(0, remaining)])
        except Exception:
            pass
        finally:
            stream.close()
    selector.close()
    duration = time.monotonic() - start
    rc = process.poll()
    (outdir / "stdout.txt").write_bytes(buffers["stdout"])
    (outdir / "stderr.txt").write_bytes(buffers["stderr"])
    result = {
        "command": command,
        "exit_code": rc,
        "stop_reason": stop_reason or "completed",
        "duration_seconds": round(duration, 3),
        "peak_rss_kib": peak_rss_kib,
        "stdout_bytes": len(buffers["stdout"]),
        "stderr_bytes": len(buffers["stderr"]),
        "swap_before": before_swap,
        "swap_after": command_output(["sysctl", "vm.swapusage"]),
        "memory_pressure_before": before_pressure,
        "memory_pressure_after": command_output(["memory_pressure"]),
        "disk_free_bytes_after": shutil.disk_usage(outdir).free,
    }
    (outdir / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--max-log-mib", type=int, default=10)
    parser.add_argument("--min-free-gib", type=int, default=20)
    parser.add_argument(
        "--max-swap-growth-mib", type=int, default=0,
        help="kill when swap used grows by more than this many MiB; 0 disables",
    )
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command and args.command[0] == "--" else args.command
    if not command:
        parser.error("command required after --")
    result = run_guarded(
        command, args.outdir, args.timeout,
        args.max_log_mib * 1024 * 1024,
        args.min_free_gib * 1024 ** 3,
        args.max_swap_growth_mib,
    )
    print(json.dumps({k: result[k] for k in (
        "exit_code", "stop_reason", "duration_seconds", "peak_rss_kib",
        "stdout_bytes", "stderr_bytes", "disk_free_bytes_after",
    )}, sort_keys=True))
    return 0 if result["stop_reason"] == "completed" and result["exit_code"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
