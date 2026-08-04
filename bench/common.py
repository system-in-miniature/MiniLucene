from __future__ import annotations

import math
import os
import platform
import statistics
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path


def _percentile(values: list[float], percentile: float) -> float:
    ordered = sorted(values)
    rank = max(1, math.ceil(percentile * len(ordered)))
    return ordered[rank - 1]


def latency_summary(values_ms: list[float]) -> dict[str, float | int]:
    if not values_ms:
        raise ValueError("latency samples must not be empty")
    return {
        "samples": len(values_ms),
        "median_ms": statistics.median(values_ms),
        "p50_ms": _percentile(values_ms, 0.50),
        "p95_ms": _percentile(values_ms, 0.95),
        "p99_ms": _percentile(values_ms, 0.99),
    }


def throughput_summary(values: list[float]) -> dict[str, float | int]:
    if not values:
        raise ValueError("throughput samples must not be empty")
    minimum = min(values)
    maximum = max(values)
    return {
        "samples": len(values),
        "median": statistics.median(values),
        "spread": maximum - minimum,
        "minimum": minimum,
        "maximum": maximum,
    }


def _command(*arguments: str) -> str:
    try:
        return subprocess.run(
            arguments,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as error:
        return f"unavailable: {error}"


def environment_snapshot(repository: Path) -> dict[str, object]:
    meminfo: dict[str, str] = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, value = line.split(":", 1)
            if key in {"MemTotal", "MemAvailable"}:
                meminfo[key] = value.strip()
    except OSError as error:
        meminfo["error"] = str(error)
    release = platform.release()
    return {
        "captured_at_utc": datetime.now(UTC).isoformat(),
        "cpu_lscpu": _command("lscpu"),
        "memory": meminfo,
        "kernel": release,
        "platform": platform.platform(),
        "wsl2": "microsoft-standard-wsl2" in release.lower(),
        "python": sys.version,
        "python_executable": sys.executable,
        "logical_cpus": os.cpu_count(),
        "git_commit": _command("git", "-C", str(repository), "rev-parse", "HEAD"),
        "power_state": "unknown; CPU governor, host load, thermal state, and AC/battery state were not controlled",
    }
