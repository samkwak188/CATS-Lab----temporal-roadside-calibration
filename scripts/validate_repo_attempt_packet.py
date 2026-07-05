#!/usr/bin/env python3
"""Validate an external repo-attempt packet against a readiness packet."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

from provenance import file_record
from validate_repo_attempt_note import canonical, parse_fields, split_sections


REQUIRED_PACKET_FIELDS = [
    "packet_type",
    "packet_status",
    "method_id",
    "scene_id",
    "claim_level",
    "readiness",
    "artifact_paths",
    "artifact_records",
    "completion_checklist",
    "validation_commands",
    "provenance",
]
REQUIRED_ARTIFACT_KEYS = [
    "scene_intake_bundle",
    "scene_card",
    "frame_manifest",
    "run_plan_json",
    "result_json",
    "frame_list",
    "run_manifest",
    "attempt_note",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate an external repo-attempt packet.")
    parser.add_argument("--packet", required=True, help="Repo-attempt packet JSON.")
    parser.add_argument("--readiness-json", default="", help="Override readiness JSON path.")
    parser.add_argument(
        "--require-complete",
        action="store_true",
        help="Require run-plan, result, frame-list, manifest, and attempt note artifacts to exist and match.",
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


def method_packet(readiness: dict[str, Any], method: str) -> dict[str, Any] | None:
    packets = readiness.get("packets")
    if not isinstance(packets, list):
        return None
    for packet in packets:
        if isinstance(packet, dict) and packet.get("method_id") == method:
            return packet
    return None


def field_from_note(note_text: str, section: str | None, field: str) -> str | None:
    top, sections, _ = split_sections(note_text)
    if section is None:
        fields = parse_fields(top)
    else:
        fields = parse_fields(sections.get(canonical(section), ""))
    return fields.get(canonical(field))


def validate_basic_shape(packet: dict[str, Any], errors: list[str]) -> None:
    for field in REQUIRED_PACKET_FIELDS:
        if field not in packet:
            errors.append(f"missing packet field: {field}")
    if packet.get("packet_type") != "external_repo_attempt_packet":
        errors.append("packet_type must be external_repo_attempt_packet")
    claim_level = packet.get("claim_level")
    if not isinstance(claim_level, int) or claim_level < 0 or claim_level > 8:
        errors.append("claim_level must be an integer from 0 to 8")
    if not isinstance(packet.get("scene_id"), str) or not packet.get("scene_id", "").strip():
        errors.append("scene_id must be a non-empty string")
    if not isinstance(packet.get("method_id"), str) or not packet.get("method_id", "").strip():
        errors.append("method_id must be a non-empty string")


def validate_against_readiness(
    packet: dict[str, Any],
    readiness_path: Path,
    readiness: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    method = packet.get("method_id")
    if not isinstance(method, str):
        errors.append("method_id must be available before readiness comparison")
        return None
    readiness_method = method_packet(readiness, method)
    if readiness_method is None:
        errors.append(f"readiness JSON missing method packet: {method}")
        return None

    readiness_record = file_record(readiness_path)
    packet_readiness = packet.get("readiness")
    if not isinstance(packet_readiness, dict):
        errors.append("readiness must be an object")
        return readiness_method

    if packet_readiness.get("sha256") != readiness_record.get("sha256"):
        errors.append("readiness SHA256 does not match current readiness JSON")
    if packet_readiness.get("repo_url") != readiness_method.get("repo_url"):
        errors.append("repo_url does not match readiness method packet")
    if packet_readiness.get("paper_url") != readiness_method.get("paper_url"):
        errors.append("paper_url does not match readiness method packet")
    if packet_readiness.get("required_record_fields") != readiness_method.get("required_record_fields"):
        errors.append("required_record_fields do not match readiness method packet")
    if packet_readiness.get("minimum_output_requirements") != readiness_method.get("minimum_output_requirements"):
        errors.append("minimum_output_requirements do not match readiness method packet")
    if packet.get("claim_boundary") != readiness_method.get("claim_boundary"):
        errors.append("claim_boundary does not match readiness method packet")
    if packet.get("baseline_config_version") != readiness.get("baseline_config_version"):
        errors.append("baseline_config_version does not match readiness JSON")
    if packet.get("source_attempt_note") != readiness_method.get("source_attempt_note"):
        errors.append("source_attempt_note does not match readiness method packet")
    return readiness_method


def validate_artifact_paths(packet: dict[str, Any], errors: list[str]) -> None:
    artifact_paths = packet.get("artifact_paths")
    artifact_records = packet.get("artifact_records")
    if not isinstance(artifact_paths, dict):
        errors.append("artifact_paths must be an object")
        return
    if not isinstance(artifact_records, dict):
        errors.append("artifact_records must be an object")
        return
    for key in REQUIRED_ARTIFACT_KEYS:
        path = artifact_paths.get(key)
        record = artifact_records.get(key)
        if not isinstance(path, str) or not path.strip():
            errors.append(f"artifact_paths.{key} must be a non-empty string")
            continue
        if not isinstance(record, dict):
            errors.append(f"artifact_records.{key} must be an object")
            continue
        if record.get("path") != path:
            errors.append(f"artifact_records.{key}.path does not match artifact_paths.{key}")


def validate_validation_commands(packet: dict[str, Any], errors: list[str]) -> None:
    commands = packet.get("validation_commands")
    if not isinstance(commands, list) or not commands:
        errors.append("validation_commands must be a non-empty list")
        return
    joined = "\n".join(str(command) for command in commands)
    if "validate_repo_attempt_note.py" not in joined:
        errors.append("validation_commands must include validate_repo_attempt_note.py")
    if "--require-output" not in joined:
        errors.append("validation_commands must include --require-output")
    if "validate_repo_attempt_packet.py" not in joined:
        errors.append("validation_commands must include validate_repo_attempt_packet.py")
    if "--require-complete" not in joined:
        errors.append("validation_commands must include --require-complete")


def validate_complete_artifacts(
    packet: dict[str, Any],
    readiness_method: dict[str, Any] | None,
    errors: list[str],
) -> None:
    artifact_paths = packet.get("artifact_paths")
    if not isinstance(artifact_paths, dict):
        errors.append("cannot require complete artifacts without artifact_paths")
        return

    for key in REQUIRED_ARTIFACT_KEYS:
        path_text = artifact_paths.get(key)
        if not isinstance(path_text, str):
            continue
        path = Path(path_text)
        if not path.exists():
            errors.append(f"--require-complete missing artifact: {key}: {path_text}")

    if str(packet.get("dependency_install_approval", "")).strip().lower() in {"", "pending", "not_started"}:
        errors.append("dependency_install_approval must be concrete for --require-complete")
    if str(packet.get("install_status", "")).strip().lower() not in {
        "installed",
        "installed_and_recorded",
        "approved_installed",
    }:
        errors.append("install_status must be installed, installed_and_recorded, or approved_installed for --require-complete")

    record_fields = packet.get("record_fields")
    if not isinstance(record_fields, dict) or not record_fields:
        errors.append("record_fields must be a non-empty object for --require-complete")
    else:
        for field, status in record_fields.items():
            if not isinstance(status, dict):
                errors.append(f"record_fields.{field} must be an object")
                continue
            if status.get("status") != "filled" or not str(status.get("value", "")).strip():
                errors.append(f"record field is not filled: {field}")

    requirements = packet.get("minimum_output_requirements_satisfied")
    if not isinstance(requirements, list) or not requirements:
        errors.append("minimum_output_requirements_satisfied must be a non-empty list for --require-complete")
    else:
        for item in requirements:
            if not isinstance(item, dict):
                errors.append("minimum_output_requirements_satisfied entries must be objects")
                continue
            if item.get("status") != "satisfied":
                errors.append(f"minimum output requirement is not satisfied: {item.get('requirement')}")

    result_path = Path(str(artifact_paths.get("result_json", "")))
    if result_path.exists():
        try:
            load_json_object(result_path)
        except ValueError as exc:
            errors.append(f"result_json must be a JSON object: {exc}")

    manifest_path = Path(str(artifact_paths.get("run_manifest", "")))
    if manifest_path.exists():
        try:
            manifest = load_json_object(manifest_path)
        except ValueError as exc:
            errors.append(f"run_manifest must be a JSON object: {exc}")
        else:
            if manifest.get("exit_code") != 0:
                errors.append("run_manifest exit_code must be 0 for a complete output-producing packet")

    attempt_note_path = Path(str(artifact_paths.get("attempt_note", "")))
    if attempt_note_path.exists():
        note_result = subprocess.run(
            [
                sys.executable,
                "scripts/validate_repo_attempt_note.py",
                "--note",
                str(attempt_note_path),
                "--require-output",
            ],
            capture_output=True,
            text=True,
        )
        if note_result.returncode != 0:
            errors.append("attempt note did not pass validate_repo_attempt_note.py --require-output")
            if note_result.stderr.strip():
                errors.append(note_result.stderr.strip())
        try:
            note_text = attempt_note_path.read_text()
        except OSError as exc:
            errors.append(f"could not read attempt note: {exc}")
            return
        if field_from_note(note_text, None, "Repo URL") != packet.get("readiness", {}).get("repo_url"):
            errors.append("attempt note Repo URL does not match readiness repo URL")
        if field_from_note(note_text, "Input", "Scene ID") != packet.get("scene_id"):
            errors.append("attempt note Scene ID does not match packet scene_id")
        if field_from_note(note_text, "Output", "Output path") != artifact_paths.get("result_json"):
            errors.append("attempt note Output path does not match packet result_json")
        note_claim = field_from_note(note_text, None, "Claim level")
        if note_claim is not None:
            try:
                if int(note_claim) != packet.get("claim_level"):
                    errors.append("attempt note Claim level does not match packet claim_level")
            except ValueError:
                errors.append("attempt note Claim level is not an integer")
        if readiness_method is not None:
            claim_wording = (field_from_note(note_text, None, "Claim wording") or "").lower()
            for phrase in ["reproduced", "validated locally", "outperforms baseline"]:
                if phrase in claim_wording:
                    errors.append(f"attempt note claim wording contains forbidden phrase: {phrase}")


def main() -> int:
    args = parse_args()
    packet_path = Path(args.packet)
    try:
        packet = load_json_object(packet_path)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    validate_basic_shape(packet, errors)

    readiness_path_text = args.readiness_json or packet.get("readiness", {}).get("path")
    if not isinstance(readiness_path_text, str) or not readiness_path_text.strip():
        errors.append("readiness path missing; provide --readiness-json or packet.readiness.path")
        readiness_method = None
    else:
        readiness_path = Path(readiness_path_text)
        try:
            readiness = load_json_object(readiness_path)
        except ValueError as exc:
            errors.append(str(exc))
            readiness_method = None
        else:
            readiness_method = validate_against_readiness(packet, readiness_path, readiness, errors)

    validate_artifact_paths(packet, errors)
    validate_validation_commands(packet, errors)
    if args.require_complete:
        validate_complete_artifacts(packet, readiness_method, errors)

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {packet_path}")
    print(f"Method: {packet.get('method_id')}")
    print(f"Scene: {packet.get('scene_id')}")
    print(f"Packet status: {packet.get('packet_status')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
