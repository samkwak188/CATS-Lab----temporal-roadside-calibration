#!/usr/bin/env python3
"""Validate a comparison-readiness report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
from typing import Any


REQUIRED_FIELDS = [
    "date",
    "report_type",
    "scene_id",
    "comparison_status",
    "selected_external_methods",
    "gates",
    "claim_policy",
    "validation_commands",
    "provenance",
]
REQUIRED_GATES = [
    "scene_evidence",
    "local_geometry_control",
    "visual_review",
    "temporal_stability",
    "downstream_sensitivity",
    "external_attempt_packets",
    "comparison_summary",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a comparison-readiness report.")
    parser.add_argument("--report", required=True, help="Comparison-readiness JSON report.")
    parser.add_argument(
        "--require-comparison",
        action="store_true",
        help="Require every comparison gate and downstream validator to pass.",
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


def validate_shape(report: dict[str, Any], errors: list[str]) -> None:
    for field in REQUIRED_FIELDS:
        if field not in report:
            errors.append(f"missing report field: {field}")
    if report.get("report_type") != "comparison_readiness_report":
        errors.append("report_type must be comparison_readiness_report")
    if not isinstance(report.get("scene_id"), str) or not report.get("scene_id", "").strip():
        errors.append("scene_id must be a non-empty string")
    gates = report.get("gates")
    if not isinstance(gates, dict):
        errors.append("gates must be an object")
        return
    for gate_name in REQUIRED_GATES:
        gate = gates.get(gate_name)
        if not isinstance(gate, dict):
            errors.append(f"missing gate: {gate_name}")
            continue
        if gate.get("name") != gate_name:
            errors.append(f"gate {gate_name} name mismatch")
        if gate.get("status") not in {"ready", "blocked"}:
            errors.append(f"gate {gate_name} status must be ready or blocked")
        if not isinstance(gate.get("artifacts"), list):
            errors.append(f"gate {gate_name} artifacts must be a list")
    policy = report.get("claim_policy")
    if not isinstance(policy, dict):
        errors.append("claim_policy must be an object")
    elif not isinstance(policy.get("claim_level"), int):
        errors.append("claim_policy.claim_level must be an integer")
    commands = report.get("validation_commands")
    if not isinstance(commands, list) or not commands:
        errors.append("validation_commands must be a non-empty list")


def artifact_paths(report: dict[str, Any], gate_name: str) -> list[str]:
    gate = report.get("gates", {}).get(gate_name, {})
    paths: list[str] = []
    for record in gate.get("artifacts", []):
        if isinstance(record, dict) and isinstance(record.get("path"), str) and record["path"]:
            paths.append(record["path"])
    return paths


def run_validator(command: list[str], errors: list[str], label: str) -> None:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        errors.append(f"{label} failed: {' '.join(command)}")
        if result.stderr.strip():
            errors.append(result.stderr.strip())


def validate_required_artifacts(report: dict[str, Any], errors: list[str]) -> None:
    if report.get("comparison_status") != "ready_for_method_comparison":
        errors.append("comparison_status must be ready_for_method_comparison")
    if report.get("claim_policy", {}).get("claim_level") < 5:
        errors.append("claim level must be at least 5 for comparison")
    for gate_name in REQUIRED_GATES:
        gate = report.get("gates", {}).get(gate_name, {})
        if gate.get("status") != "ready":
            errors.append(f"gate is not ready: {gate_name}")
        for record in gate.get("artifacts", []):
            if not isinstance(record, dict):
                errors.append(f"gate {gate_name} has a non-object artifact record")
                continue
            path_text = record.get("path")
            if record.get("required", True) and (not isinstance(path_text, str) or not Path(path_text).exists()):
                errors.append(f"required artifact missing for {gate_name}: {path_text}")

    for packet_path in artifact_paths(report, "external_attempt_packets"):
        run_validator(
            [
                sys.executable,
                "scripts/validate_repo_attempt_packet.py",
                "--packet",
                packet_path,
                "--require-complete",
            ],
            errors,
            "repo attempt packet validation",
        )

    visual_paths = artifact_paths(report, "visual_review")
    if visual_paths:
        run_validator(
            [
                sys.executable,
                "scripts/validate_visual_review_note.py",
                "--note",
                visual_paths[0],
                "--require-artifacts",
            ],
            errors,
            "visual review validation",
        )
    else:
        errors.append("visual review path is missing")


def main() -> int:
    args = parse_args()
    try:
        report = load_json_object(Path(args.report))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    validate_shape(report, errors)
    if args.require_comparison:
        validate_required_artifacts(report, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {args.report}")
    print(f"Scene: {report.get('scene_id')}")
    print(f"Comparison status: {report.get('comparison_status')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
