"""Shared provenance helpers for calibration research scripts."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import platform
import sys
from datetime import datetime, timezone
from typing import Any, Iterable


def sha256_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def file_record(path_like: str | Path) -> dict[str, Any]:
    path = Path(path_like)
    record: dict[str, Any] = {
        "path": str(path),
        "exists": path.exists(),
    }
    if path.exists() and path.is_file():
        stat = path.stat()
        record["size_bytes"] = stat.st_size
        record["sha256"] = sha256_file(path)
    return record


def package_version(module_name: str) -> str | None:
    try:
        module = __import__(module_name)
    except ImportError:
        return None
    return getattr(module, "__version__", None)


def build_provenance(
    script_path: str | Path,
    inputs: Iterable[str | Path] = (),
    declared_outputs: Iterable[str | Path] = (),
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a compact provenance payload suitable for JSON/Markdown outputs."""

    packages = {
        "opencv": package_version("cv2"),
        "numpy": package_version("numpy"),
    }
    payload: dict[str, Any] = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "cwd": os.getcwd(),
        "argv": sys.argv,
        "script": file_record(script_path),
        "environment": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "packages": packages,
        },
        "inputs": [file_record(path) for path in inputs],
        "declared_outputs": [str(path) for path in declared_outputs],
    }
    if extra:
        payload["extra"] = extra
    return payload
