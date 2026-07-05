#!/usr/bin/env python3
"""Validate a scene card before using a dataset or video in experiments."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any


REQUIRED_FIELDS = [
    "scene_id",
    "owner_source",
    "access_status",
    "license_terms",
    "receipt_date",
    "storage_path",
    "checksum",
    "privacy_status",
    "redistribution_allowed",
    "camera_type",
    "resolution",
    "fps",
    "duration",
    "fixed_ptz_unknown",
    "lens_type",
    "weather_lighting",
    "road_type",
    "known_distances",
    "calibration_files",
    "map_satellite_available",
    "lidar_radar_gps_available",
    "ground_truth_speed",
    "ground_truth_tracks",
    "known_av_labels",
    "allowed_outputs",
    "notes",
]

PLACEHOLDER_VALUES = {"", "unknown", "none", "template", "tbd", "todo"}
SCENE_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
SHA256_RE = re.compile(r"^(?:sha256:)?[0-9a-fA-F]{64}$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a scene-card JSON file.")
    parser.add_argument("--card", required=True, help="Scene-card JSON path.")
    parser.add_argument(
        "--require-storage",
        action="store_true",
        help="Treat missing storage_path as an error.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Reject placeholder values and verify checksum when possible.",
    )
    return parser.parse_args()


def load_card(path: Path) -> dict[str, Any]:
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("scene card must be a JSON object")
    return data


def empty_value(value: Any) -> bool:
    return value is None or value == "" or value == []


def placeholder_value(value: Any) -> bool:
    if empty_value(value):
        return True
    return isinstance(value, str) and value.strip().lower() in PLACEHOLDER_VALUES


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalized_sha256(value: str) -> str:
    return value.split(":", 1)[1].lower() if value.lower().startswith("sha256:") else value.lower()


def main() -> int:
    args = parse_args()
    card_path = Path(args.card)

    try:
        card = load_card(card_path)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []

    for field in REQUIRED_FIELDS:
        if field not in card:
            errors.append(f"missing required field: {field}")
        elif empty_value(card[field]):
            warnings.append(f"empty field: {field}")
        elif args.strict and placeholder_value(card[field]):
            errors.append(f"strict mode rejects placeholder field: {field}")

    scene_id = card.get("scene_id")
    if not isinstance(scene_id, str) or not scene_id:
        errors.append("scene_id must be a non-empty string")
    elif any(ch.isspace() for ch in scene_id):
        errors.append("scene_id must not contain whitespace")
    elif not SCENE_ID_RE.match(scene_id):
        errors.append("scene_id must use only letters, numbers, underscore, dash, or dot")

    storage_path = card.get("storage_path")
    storage_exists = False
    storage_file = False
    if isinstance(storage_path, str) and not placeholder_value(storage_path):
        storage = Path(storage_path)
        storage_exists = storage.exists()
        storage_file = storage.is_file()
        if not storage_exists:
            message = f"storage_path does not exist: {storage_path}"
            if args.require_storage or args.strict:
                errors.append(message)
            else:
                warnings.append(message)
    elif args.require_storage or args.strict:
        errors.append("storage_path is required and must point to an existing file or directory")
    elif storage_path is not None and not isinstance(storage_path, str):
        errors.append("storage_path must be a string")

    redistribution = card.get("redistribution_allowed")
    if not isinstance(redistribution, bool):
        errors.append("redistribution_allowed must be a boolean")

    checksum = card.get("checksum")
    if checksum is not None and not isinstance(checksum, str):
        errors.append("checksum must be a string")
    elif isinstance(checksum, str) and not placeholder_value(checksum):
        if not SHA256_RE.match(checksum):
            errors.append("checksum must be sha256:<64 hex chars> or a 64-char hex digest")
        elif storage_exists and storage_file:
            expected = normalized_sha256(checksum)
            actual = sha256_file(Path(storage_path))
            if actual != expected:
                errors.append("checksum does not match storage_path file")
        elif storage_exists and not storage_file:
            warnings.append("checksum format is valid but was not compared because storage_path is a directory")
    elif args.strict:
        errors.append("strict mode requires checksum as sha256:<64 hex chars>")

    numeric_optional = ["fps", "duration"]
    for field in numeric_optional:
        value = card.get(field)
        if isinstance(value, str) and value.lower() in {"unknown", "none"}:
            continue
        if value is not None and not isinstance(value, (int, float, str)):
            errors.append(f"{field} must be numeric or a descriptive string")

    for warning in warnings:
        print(f"WARNING: {warning}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {card_path}")
    print(f"Scene ID: {card.get('scene_id')}")
    print(f"Access status: {card.get('access_status')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
