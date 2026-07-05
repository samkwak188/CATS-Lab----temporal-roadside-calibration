#!/usr/bin/env python3
"""Build a machine-readable packet for an external repo attempt."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance, file_record


DEFAULT_READINESS_JSON = "research/results/first_wave_baseline_readiness_20260705.json"
METHOD_RESULT_FILES = {
    "geocalib": "geocalib_results.json",
    "anycalib": "anycalib_results.json",
    "deep_vp": "deep_vp_preview_results.json",
}
ARTIFACT_KEYS = [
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
    parser = argparse.ArgumentParser(description="Build an external repo-attempt packet.")
    parser.add_argument("--readiness-json", default=DEFAULT_READINESS_JSON, help="First-wave readiness JSON.")
    parser.add_argument("--method", required=True, choices=sorted(METHOD_RESULT_FILES), help="Method ID.")
    parser.add_argument("--scene-id", required=True, help="Scene ID for the attempted run.")
    parser.add_argument("--run-plan-json", default="", help="Scene-specific external baseline run plan JSON.")
    parser.add_argument("--scene-intake-bundle", default="", help="Validated scene-intake bundle JSON.")
    parser.add_argument("--scene-card", default="", help="Strict scene card JSON.")
    parser.add_argument("--frame-manifest", default="", help="Frame extraction manifest JSON.")
    parser.add_argument("--result-json", default="", help="Method output JSON.")
    parser.add_argument("--frame-list", default="", help="Frame-list handoff written for the external repo.")
    parser.add_argument("--run-manifest", default="", help="Run manifest JSON for the external attempt.")
    parser.add_argument("--attempt-note", default="", help="Repo attempt Markdown note.")
    parser.add_argument("--dependency-install-approval", default="pending", help="Install approval evidence or status.")
    parser.add_argument("--install-status", default="not_started", help="External dependency install status.")
    parser.add_argument(
        "--record-field",
        action="append",
        default=[],
        help="Method-specific record field as name=value. Repeat as needed.",
    )
    parser.add_argument(
        "--satisfied-requirement",
        action="append",
        default=[],
        help="Minimum output requirement string satisfied by this attempt. Repeat as needed.",
    )
    parser.add_argument("--claim-level", type=int, default=0, help="Claim level assigned to this packet.")
    parser.add_argument("--output-json", required=True, help="Output packet JSON path.")
    parser.add_argument("--output-md", default="", help="Optional output packet Markdown path.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Report date.")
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


def method_packet(readiness: dict[str, Any], method: str) -> dict[str, Any]:
    packets = readiness.get("packets")
    if not isinstance(packets, list):
        raise ValueError("readiness JSON must contain a packets list")
    for packet in packets:
        if isinstance(packet, dict) and packet.get("method_id") == method:
            return packet
    raise ValueError(f"readiness JSON does not contain method packet: {method}")


def compact_date(date_text: str) -> str:
    return date_text.replace("-", "")


def default_artifact_paths(args: argparse.Namespace) -> dict[str, str]:
    scene = args.scene_id
    method = args.method
    output_dir = f"outputs/{method}/{scene}"
    day = compact_date(args.date)
    defaults = {
        "scene_intake_bundle": f"research/results/{scene}_intake_bundle.json",
        "scene_card": f"data/scenes/{scene}.json",
        "frame_manifest": f"data/frames/{scene}/manifest.json",
        "run_plan_json": f"research/results/{scene}_{method}_run_plan.json",
        "result_json": f"{output_dir}/{METHOD_RESULT_FILES[method]}",
        "frame_list": f"{output_dir}/frame_list.txt",
        "run_manifest": f"research/run_manifests/{scene}_{method}_external_attempt_manifest.json",
        "attempt_note": f"research/results/{scene}_{method}_attempt_{day}.md",
    }
    provided = {
        "scene_intake_bundle": args.scene_intake_bundle,
        "scene_card": args.scene_card,
        "frame_manifest": args.frame_manifest,
        "run_plan_json": args.run_plan_json,
        "result_json": args.result_json,
        "frame_list": args.frame_list,
        "run_manifest": args.run_manifest,
        "attempt_note": args.attempt_note,
    }
    return {key: provided[key] or defaults[key] for key in ARTIFACT_KEYS}


def parse_key_value_items(items: list[str]) -> dict[str, str]:
    parsed: dict[str, str] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"record field must use name=value form: {item}")
        key, value = item.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key or not value:
            raise ValueError(f"record field must use non-empty name=value form: {item}")
        parsed[key] = value
    return parsed


def record_field_statuses(packet: dict[str, Any], provided: dict[str, str]) -> dict[str, dict[str, str]]:
    fields: dict[str, dict[str, str]] = {}
    for field in packet.get("required_record_fields", []):
        value = provided.get(str(field), "")
        fields[str(field)] = {
            "status": "filled" if value else "pending_completed_attempt",
            "value": value,
        }
    return fields


def requirement_statuses(packet: dict[str, Any], satisfied: set[str]) -> list[dict[str, str]]:
    statuses: list[dict[str, str]] = []
    for requirement in packet.get("minimum_output_requirements", []):
        requirement_text = str(requirement)
        statuses.append(
            {
                "requirement": requirement_text,
                "status": "satisfied" if requirement_text in satisfied else "pending_completed_attempt",
            }
        )
    return statuses


def artifact_status(records: dict[str, dict[str, Any]]) -> str:
    existing = [key for key, record in records.items() if record.get("exists")]
    if not existing:
        return "template_ready"
    if len(existing) == len(records):
        return "ready_for_completed_validation"
    return "partial_artifacts_present"


def build_completion_checklist(packet: dict[str, Any], artifact_paths: dict[str, str]) -> list[dict[str, str]]:
    checklist = [
        {
            "gate": "readiness_packet",
            "required_evidence": "method packet exists in first-wave readiness JSON",
            "current_status": "satisfied",
        },
        {
            "gate": "scene_intake",
            "required_evidence": artifact_paths["scene_intake_bundle"],
            "current_status": "pending_until_file_exists",
        },
        {
            "gate": "scene_card",
            "required_evidence": artifact_paths["scene_card"],
            "current_status": "pending_until_file_exists",
        },
        {
            "gate": "frame_manifest",
            "required_evidence": artifact_paths["frame_manifest"],
            "current_status": "pending_until_file_exists",
        },
        {
            "gate": "run_plan",
            "required_evidence": artifact_paths["run_plan_json"],
            "current_status": "pending_until_file_exists",
        },
        {
            "gate": "method_output",
            "required_evidence": artifact_paths["result_json"],
            "current_status": "pending_until_file_exists",
        },
        {
            "gate": "frame_list",
            "required_evidence": artifact_paths["frame_list"],
            "current_status": "pending_until_file_exists",
        },
        {
            "gate": "run_manifest",
            "required_evidence": artifact_paths["run_manifest"],
            "current_status": "pending_until_file_exists",
        },
        {
            "gate": "repo_attempt_note",
            "required_evidence": artifact_paths["attempt_note"],
            "current_status": "pending_until_validated_with_require_output",
        },
    ]
    for item in packet.get("minimum_output_requirements", []):
        checklist.append(
            {
                "gate": "method_minimum_output",
                "required_evidence": str(item),
                "current_status": "pending_completed_attempt",
            }
        )
    return checklist


def validation_commands(packet_json: str, artifact_paths: dict[str, str]) -> list[str]:
    return [
        f"python3 scripts/validate_repo_attempt_note.py --note {artifact_paths['attempt_note']}",
        f"python3 scripts/validate_repo_attempt_note.py --note {artifact_paths['attempt_note']} --require-output",
        f"python3 scripts/validate_repo_attempt_packet.py --packet {packet_json}",
        f"python3 scripts/validate_repo_attempt_packet.py --packet {packet_json} --require-complete",
    ]


def build_packet(args: argparse.Namespace, readiness: dict[str, Any], method_readiness: dict[str, Any]) -> dict[str, Any]:
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None
    artifact_paths = default_artifact_paths(args)
    artifact_records = {key: file_record(path) for key, path in artifact_paths.items()}
    readiness_record = file_record(args.readiness_json)
    packet_status = artifact_status(artifact_records)
    provided_record_fields = parse_key_value_items(args.record_field)
    satisfied_requirements = set(args.satisfied_requirement)

    packet = {
        "date": args.date,
        "packet_type": "external_repo_attempt_packet",
        "packet_status": packet_status,
        "method_id": args.method,
        "scene_id": args.scene_id,
        "claim_level": args.claim_level,
        "claim_boundary": method_readiness.get("claim_boundary"),
        "baseline_config_version": readiness.get("baseline_config_version"),
        "source_attempt_note": method_readiness.get("source_attempt_note"),
        "dependency_install_approval": args.dependency_install_approval,
        "install_status": args.install_status,
        "readiness": {
            "path": args.readiness_json,
            "sha256": readiness_record.get("sha256"),
            "overall_packet_status": readiness.get("packet_status"),
            "method_packet_status": method_readiness.get("packet_status"),
            "method_execution_status": method_readiness.get("execution_status"),
            "repo_url": method_readiness.get("repo_url"),
            "paper_url": method_readiness.get("paper_url"),
            "source_urls": method_readiness.get("source_urls", []),
            "required_record_fields": method_readiness.get("required_record_fields", []),
            "minimum_output_requirements": method_readiness.get("minimum_output_requirements", []),
            "expected_outputs": method_readiness.get("expected_outputs", []),
            "forbidden_claims_until_validated": method_readiness.get("forbidden_claims_until_validated", []),
        },
        "artifact_paths": artifact_paths,
        "artifact_records": artifact_records,
        "record_fields": record_field_statuses(method_readiness, provided_record_fields),
        "minimum_output_requirements_satisfied": requirement_statuses(method_readiness, satisfied_requirements),
        "forbidden_claims_scan": {
            "status": "pending_completed_attempt",
            "source": "claim wording must be checked before this packet can support a completed attempt claim",
        },
        "completion_checklist": build_completion_checklist(method_readiness, artifact_paths),
        "attempt_record_template": {
            "common_fields": [
                "repo commit hash or tag",
                "dependency versions",
                "checkpoint or model source",
                "checkpoint or model hash",
                "exact command",
                "scene ID",
                "frame manifest path",
                "output JSON path",
                "run manifest path",
                "validated repo attempt note path",
            ],
            "method_specific_fields": method_readiness.get("required_record_fields", []),
        },
        "validation_commands": validation_commands(args.output_json, artifact_paths),
        "claim_policy": {
            "packet_claim_level": args.claim_level,
            "pre_completion_claim": "attempt packet template only; no local execution is proven by this packet before artifacts exist",
            "completion_claim_ceiling": "locally attempted external baseline; reproduction, superiority, and calibration-quality claims require comparison evidence",
        },
        "files": {
            "readiness_json": readiness_record,
        },
        "provenance": build_provenance(
            script_path=__file__,
            inputs=[args.readiness_json],
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={
                "packet_type": "external_repo_attempt_packet",
                "packet_status": packet_status,
                "method_id": args.method,
                "scene_id": args.scene_id,
            },
        ),
    }
    return packet


def render_markdown(packet: dict[str, Any]) -> str:
    lines = [
        "# External Repo Attempt Packet",
        "",
        f"Date: {packet['date']}",
        f"Packet status: {packet['packet_status']}",
        f"Method ID: {packet['method_id']}",
        f"Scene ID: {packet['scene_id']}",
        f"Claim level: {packet['claim_level']}",
        f"Baseline config version: {packet['baseline_config_version']}",
        f"Install status: {packet['install_status']}",
        "",
        "## Claim Policy",
        "",
        f"- Before completion: {packet['claim_policy']['pre_completion_claim']}",
        f"- Completion ceiling: {packet['claim_policy']['completion_claim_ceiling']}",
        f"- Claim boundary: {packet['claim_boundary']}",
        "",
        "## Readiness Source",
        "",
        f"- Readiness JSON: {packet['readiness']['path']}",
        f"- Readiness SHA256: {packet['readiness']['sha256']}",
        f"- Method packet status: {packet['readiness']['method_packet_status']}",
        f"- Method execution status: {packet['readiness']['method_execution_status']}",
        f"- Repo URL: {packet['readiness']['repo_url']}",
        f"- Paper URL: {packet['readiness']['paper_url']}",
        "",
        "## Artifact Paths",
        "",
        "| Artifact | Path | Exists |",
        "|---|---|---|",
    ]
    for key, record in packet["artifact_records"].items():
        lines.append(f"| {key} | {record['path']} | {record['exists']} |")

    lines.extend(["", "## Minimum Output Requirements", ""])
    lines.extend(f"- {item}" for item in packet["readiness"]["minimum_output_requirements"])
    lines.extend(["", "## Required Record Fields", ""])
    for field, status in packet["record_fields"].items():
        value = status["value"] or "pending_completed_attempt"
        lines.append(f"- {field}: {status['status']} ({value})")
    lines.extend(["", "## Minimum Requirement Status", ""])
    for item in packet["minimum_output_requirements_satisfied"]:
        lines.append(f"- {item['requirement']}: {item['status']}")
    lines.extend(["", "## Completion Checklist", ""])
    for item in packet["completion_checklist"]:
        lines.append(f"- {item['gate']}: {item['required_evidence']} [{item['current_status']}]")
    lines.extend(["", "## Validation Commands", "", "```bash", *packet["validation_commands"], "```", ""])
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    try:
        readiness = load_json_object(Path(args.readiness_json))
        method_readiness = method_packet(readiness, args.method)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.claim_level < 0 or args.claim_level > 8:
        print("ERROR: --claim-level must be between 0 and 8", file=sys.stderr)
        return 2

    try:
        packet = build_packet(args, readiness, method_readiness)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(packet, f, indent=2)
    if args.output_md:
        output_md = Path(args.output_md)
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(packet))

    print(f"Wrote repo-attempt packet: {output_json}")
    if args.output_md:
        print(f"Wrote repo-attempt packet Markdown: {args.output_md}")
    print(f"Packet status: {packet['packet_status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
