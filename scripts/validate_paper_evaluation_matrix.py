#!/usr/bin/env python3
"""Validate a paper-facing evaluation matrix."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any


REQUIRED_TOP_FIELDS = [
    "date",
    "matrix_type",
    "matrix_status",
    "maximum_reportable_claim_level",
    "maximum_reportable_claim_wording",
    "empirical_real_scene_claims_allowed",
    "current_workspace_status",
    "claim_level_rows",
    "paper_assembly_order",
    "validation_commands",
    "files",
    "provenance",
]
REQUIRED_ROW_FIELDS = [
    "claim_level",
    "claim_name",
    "paper_section",
    "allowed_wording",
    "required_artifacts",
    "required_tables",
    "required_figures_or_plots",
    "required_metrics",
    "validators_or_gates",
    "primary_source_anchors",
    "forbidden_wording",
    "current_status",
    "blocked_reason",
]
VALID_ROW_STATUSES = {"ready", "blocked"}
FORBIDDEN_CURRENT_PHRASES = [
    "real-scene calibration achieved",
    "method superiority proven",
    "autonomous vehicle identity",
    "empirical traffic result",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a paper evaluation matrix.")
    parser.add_argument("--matrix", required=True, help="Paper evaluation matrix JSON.")
    parser.add_argument(
        "--require-current-consistency",
        action="store_true",
        help="Require current status to match the conservative workspace state.",
    )
    return parser.parse_args()


def load_json_object(path: Path) -> dict[str, Any]:
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read JSON {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def has_placeholder(value: Any) -> bool:
    if isinstance(value, str):
        text = value.strip().lower()
        return text in {"", "todo", "tbd", "replace_me", "fill_me"} or "<" in value or ">" in value
    if isinstance(value, list):
        return not value or any(has_placeholder(item) for item in value)
    return value is None


def validate_shape(matrix: dict[str, Any], errors: list[str]) -> None:
    for field in REQUIRED_TOP_FIELDS:
        if field not in matrix:
            errors.append(f"missing matrix field: {field}")
    if matrix.get("matrix_type") != "paper_evaluation_matrix":
        errors.append("matrix_type must be paper_evaluation_matrix")
    rows = matrix.get("claim_level_rows")
    if not isinstance(rows, list):
        errors.append("claim_level_rows must be a list")
        return
    levels = [row.get("claim_level") for row in rows if isinstance(row, dict)]
    if sorted(levels) != list(range(9)):
        errors.append("claim_level_rows must contain exactly levels 0 through 8")
    for row in rows:
        if not isinstance(row, dict):
            errors.append("claim_level_rows entries must be objects")
            continue
        level = row.get("claim_level")
        for field in REQUIRED_ROW_FIELDS:
            if field not in row:
                errors.append(f"level {level}: missing field: {field}")
                continue
            if field not in {"claim_level", "blocked_reason"} and has_placeholder(row[field]):
                errors.append(f"level {level}: placeholder or empty value in {field}")
        if row.get("current_status") not in VALID_ROW_STATUSES:
            errors.append(f"level {level}: invalid current_status")
        if row.get("current_status") == "blocked" and not str(row.get("blocked_reason", "")).strip():
            errors.append(f"level {level}: blocked rows require blocked_reason")
        if not isinstance(row.get("claim_level"), int) or row["claim_level"] < 0 or row["claim_level"] > 8:
            errors.append(f"level {level}: claim_level must be an integer from 0 to 8")


def validate_wording(matrix: dict[str, Any], errors: list[str]) -> None:
    claim_texts = [str(matrix.get("maximum_reportable_claim_wording", ""))]
    claim_texts.extend(
        str(row.get("allowed_wording", ""))
        for row in matrix.get("claim_level_rows", [])
        if isinstance(row, dict)
    )
    serialized = "\n".join(claim_texts).lower()
    for phrase in FORBIDDEN_CURRENT_PHRASES:
        if phrase in serialized:
            errors.append(f"matrix contains forbidden phrase: {phrase}")
    for row in matrix.get("claim_level_rows", []):
        if not isinstance(row, dict):
            continue
        level = row.get("claim_level")
        allowed = str(row.get("allowed_wording", "")).lower()
        if level is not None and level < 5 and "compared" in allowed and "source" not in allowed:
            errors.append(f"level {level}: allowed wording implies comparison too early")
        if level is not None and level < 8 and "autonomous-vehicle identity" in allowed:
            errors.append(f"level {level}: allowed wording implies AV identity")


def validate_current_consistency(matrix: dict[str, Any], errors: list[str]) -> None:
    max_level = matrix.get("maximum_reportable_claim_level")
    if max_level != 1:
        errors.append("maximum_reportable_claim_level must be 1 for the current workspace")
    if matrix.get("empirical_real_scene_claims_allowed") is not False:
        errors.append("empirical_real_scene_claims_allowed must be false")
    rows = matrix.get("claim_level_rows", [])
    for row in rows:
        if not isinstance(row, dict):
            continue
        level = row.get("claim_level")
        expected = "ready" if level in {0, 1} else "blocked"
        if row.get("current_status") != expected:
            errors.append(f"level {level}: current_status should be {expected}")
    comparison = matrix.get("current_workspace_status", {}).get("comparison_readiness", {})
    if comparison.get("comparison_status") == "ready_for_method_comparison":
        errors.append("current workspace unexpectedly reports comparison-ready")


def main() -> int:
    args = parse_args()
    try:
        matrix = load_json_object(Path(args.matrix))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    validate_shape(matrix, errors)
    validate_wording(matrix, errors)
    if args.require_current_consistency:
        validate_current_consistency(matrix, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {args.matrix}")
    print(f"Maximum reportable claim level: {matrix.get('maximum_reportable_claim_level')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
