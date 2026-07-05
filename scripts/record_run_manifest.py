#!/usr/bin/env python3
"""Record a lightweight reproducibility manifest for a research command."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from datetime import datetime, timezone
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write a reproducibility manifest for a command run.")
    parser.add_argument("--output", required=True, help="Output manifest JSON path.")
    parser.add_argument("--command", required=True, help="Command that was run or is being recorded.")
    parser.add_argument("--exit-code", type=int, required=True, help="Observed command exit code.")
    parser.add_argument("--inputs", nargs="*", default=[], help="Input files to hash.")
    parser.add_argument("--outputs", nargs="*", default=[], help="Output files to hash.")
    parser.add_argument("--notes", default="", help="Free-form notes.")
    return parser.parse_args()


def sha256_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def file_record(path_text: str) -> dict[str, Any]:
    path = Path(path_text)
    exists = path.exists()
    record: dict[str, Any] = {
        "path": path_text,
        "exists": exists,
    }
    if exists and path.is_file():
        stat = path.stat()
        record["size_bytes"] = stat.st_size
        record["sha256"] = sha256_file(path)
    return record


def git_snapshot() -> dict[str, Any]:
    try:
        inside = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as exc:
        return {"available": False, "error": str(exc)}

    if inside.returncode != 0 or inside.stdout.strip() != "true":
        return {"available": True, "is_git_repo": False}

    head = subprocess.run(["git", "rev-parse", "HEAD"], check=False, capture_output=True, text=True)
    status = subprocess.run(["git", "status", "--short"], check=False, capture_output=True, text=True)
    return {
        "available": True,
        "is_git_repo": True,
        "head": head.stdout.strip() if head.returncode == 0 else None,
        "status_short": status.stdout.splitlines() if status.returncode == 0 else None,
    }


def package_version(module_name: str) -> str | None:
    try:
        module = __import__(module_name)
    except ImportError:
        return None
    return getattr(module, "__version__", None)


def main() -> int:
    args = parse_args()
    output_path = Path(args.output)

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "cwd": os.getcwd(),
        "command": args.command,
        "exit_code": args.exit_code,
        "notes": args.notes,
        "environment": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "opencv_version": package_version("cv2"),
            "numpy_version": package_version("numpy"),
        },
        "git": git_snapshot(),
        "inputs": [file_record(path) for path in args.inputs],
        "outputs": [file_record(path) for path in args.outputs],
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Wrote run manifest: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
