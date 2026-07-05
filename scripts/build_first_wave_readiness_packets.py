#!/usr/bin/env python3
"""Build readiness packets for first-wave external calibration baselines."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance, file_record


DEFAULT_SOURCE_INDEX = "research/results/external_source_index_20260705.json"
DEFAULT_BASELINE_CONFIG = "data/external_baselines/first_wave_baselines.json"
METHOD_ORDER = ["geocalib", "anycalib", "deep_vp"]
REQUIRED_BASELINE_FIELDS = [
    "display_name",
    "repo_url",
    "paper_url",
    "evidence_ids",
    "source_attempt_note",
    "claim_boundary",
    "setup_commands",
    "run_commands",
    "expected_outputs",
    "record_fields",
]
METHOD_OUTPUT_REQUIREMENTS = {
    "geocalib": [
        "output JSON from scripts/run_external_baseline.py",
        "camera model used for inference",
        "intrinsics or focal/FoV representation",
        "gravity, horizon, or up-vector output when available",
        "confidence or uncertainty output when available",
        "frame list and frame hashes",
        "repo commit hash and checkpoint/model hash",
        "validated repo attempt note with --require-output",
    ],
    "anycalib": [
        "output JSON from scripts/run_external_baseline.py",
        "AnyCalib model ID",
        "selected camera model",
        "intrinsics for the selected model",
        "FoV field, ray field, or tangent-coordinate output when available",
        "frame list and frame hashes",
        "repo commit hash and checkpoint/model hash",
        "validated repo attempt note with --require-output",
    ],
    "deep_vp": [
        "output JSON from scripts/run_external_baseline.py or method-specific preview command",
        "pretrained model source and hash",
        "input frame folder or video path",
        "vanishing point or heatmap artifact",
        "focal length and road-plane orientation output if produced",
        "stdout/stderr or failure note if preview script fails",
        "frame list and frame hashes",
        "validated repo attempt note with --require-output",
    ],
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build first-wave baseline readiness packets.")
    parser.add_argument("--source-index", default=DEFAULT_SOURCE_INDEX, help="Generated external source index JSON.")
    parser.add_argument("--baseline-config", default=DEFAULT_BASELINE_CONFIG, help="First-wave baseline config JSON.")
    parser.add_argument("--output-json", required=True, help="Output readiness packet JSON path.")
    parser.add_argument("--output-md", default="", help="Optional readiness packet Markdown path.")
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


def validate_baseline_config(config: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    baselines = config.get("baselines")
    if not isinstance(baselines, dict) or not baselines:
        return ["baseline config must contain a non-empty baselines object"]
    for method in METHOD_ORDER:
        baseline = baselines.get(method)
        if not isinstance(baseline, dict):
            errors.append(f"missing first-wave baseline: {method}")
            continue
        for field in REQUIRED_BASELINE_FIELDS:
            if field not in baseline:
                errors.append(f"{method}: missing field: {field}")
        for field in ["evidence_ids", "setup_commands", "run_commands", "expected_outputs", "record_fields"]:
            value = baseline.get(field)
            if not isinstance(value, list) or not value:
                errors.append(f"{method}: {field} must be a non-empty list")
            elif any(not isinstance(item, str) or not item.strip() for item in value):
                errors.append(f"{method}: {field} must contain non-empty strings")
        for field in ["repo_url", "paper_url"]:
            value = baseline.get(field)
            if not isinstance(value, str) or not value.startswith("https://"):
                errors.append(f"{method}: {field} must start with https://")
    return errors


def source_records_by_id(source_index: dict[str, Any]) -> dict[str, dict[str, Any]]:
    records = source_index.get("records")
    if not isinstance(records, list):
        return {}
    output: dict[str, dict[str, Any]] = {}
    for record in records:
        if isinstance(record, dict) and isinstance(record.get("id"), str):
            output[record["id"]] = record
    return output


def validate_source_index(source_index: dict[str, Any], records: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    if source_index.get("validation_status") != "ready":
        errors.append("source index validation_status must be ready")
    first_wave = source_index.get("summary", {}).get("first_wave_sources")
    if not isinstance(first_wave, list):
        errors.append("source index summary.first_wave_sources must be a list")
        first_wave = []
    for method in METHOD_ORDER:
        if method not in records:
            errors.append(f"source index missing record for first-wave method: {method}")
        if method not in first_wave:
            errors.append(f"source index does not mark method as first-wave: {method}")
    return errors


def command_templates(method: str, baseline: dict[str, Any]) -> dict[str, list[str]]:
    return {
        "scene_intake": [
            "python3 scripts/plan_post_approval_scene_workflow.py --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-id <scene> --storage-path data/raw_videos/<scene>.mp4 --output-json research/results/<scene>_post_approval_workflow_plan.json --output-md research/results/<scene>_post_approval_workflow_plan.md",
            "python3 scripts/validate_scene_intake_bundle.py --scene-id <scene> --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --readiness-report research/results/<scene>_readiness_report.json --handoff-packet research/results/<scene>_handoff_packet.json --require-handoff --output-json research/results/<scene>_intake_bundle.json --output-md research/results/<scene>_intake_bundle.md",
        ],
        "method_plan": [
            f"python3 scripts/plan_external_baseline_run.py --method {method} --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --plan-json research/results/<scene>_{method}_run_plan.json --plan-md research/results/<scene>_{method}_run_plan.md"
        ],
        "setup": list(baseline["setup_commands"]),
        "run": list(baseline["run_commands"]),
        "record_and_validate": [
            "python3 scripts/record_run_manifest.py --output research/run_manifests/<scene>_<method>_external_attempt_manifest.json --command \"<exact command>\" --exit-code <exit_code> --inputs <inputs> --outputs <outputs> --notes \"<method> external baseline attempt\"",
            "python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md",
            "python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md --require-output",
        ],
    }


def build_packet(method: str, baseline: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    blocking_conditions = [
        "no approved real scene intake bundle",
        "no real frame manifest for this method",
        "external dependencies are not installed or approved",
        "no output-producing repo attempt note",
    ]
    return {
        "method_id": method,
        "display_name": baseline["display_name"],
        "packet_status": "ready_for_scene_specific_planning",
        "execution_status": "blocked_until_scene_and_install",
        "source_decision": source.get("decision"),
        "source_readiness_score": source.get("readiness_score"),
        "source_urls": source.get("primary_urls", []),
        "repo_url": baseline["repo_url"],
        "paper_url": baseline["paper_url"],
        "source_attempt_note": baseline["source_attempt_note"],
        "claim_level_before_execution": 0,
        "claim_boundary": baseline["claim_boundary"],
        "source_claim_boundary": source.get("claim_boundary"),
        "blocking_conditions": blocking_conditions,
        "preconditions_before_execution": [
            "approved scene intake bundle",
            "strict scene-card validation",
            "frame manifest with hashes",
            "source-index-backed method decision",
            "method run plan",
            "dependency install approval",
            "repo commit and model/checkpoint hash capture",
        ],
        "expected_outputs": baseline["expected_outputs"],
        "required_record_fields": baseline["record_fields"],
        "minimum_output_requirements": METHOD_OUTPUT_REQUIREMENTS[method],
        "commands": command_templates(method, baseline),
        "forbidden_claims_until_validated": [
            "installed",
            "attempted",
            "run",
            "reproduced",
            "validated locally",
            "outperforms baseline",
        ],
    }


def build_report(args: argparse.Namespace, source_index: dict[str, Any], baseline_config: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    records = source_records_by_id(source_index)
    errors = validate_source_index(source_index, records)
    errors.extend(validate_baseline_config(baseline_config))
    packets: list[dict[str, Any]] = []
    baselines = baseline_config.get("baselines", {})
    if isinstance(baselines, dict):
        for method in METHOD_ORDER:
            baseline = baselines.get(method)
            source = records.get(method)
            if isinstance(baseline, dict) and isinstance(source, dict) and not any(
                error.startswith(f"{method}:") or error.endswith(f": {method}") for error in errors
            ):
                packets.append(build_packet(method, baseline, source))

    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None
    report = {
        "date": args.date,
        "packet_status": "ready" if not errors else "blocked",
        "validation_errors": errors,
        "method_order": METHOD_ORDER,
        "source_index_summary": {
            "path": args.source_index,
            "validation_status": source_index.get("validation_status"),
            "first_wave_sources": source_index.get("summary", {}).get("first_wave_sources", []),
            "currently_blocked_sources": source_index.get("summary", {}).get("currently_blocked_sources", []),
        },
        "baseline_config_version": baseline_config.get("version"),
        "packets": packets,
        "claim_policy": {
            "readiness_packet_claim_level": 0,
            "readiness_packet_claim": "First-wave method readiness only; no dependency install, local execution, or empirical calibration is proven.",
            "method_claim_requires": [
                "scene-intake bundle ready for mentor review",
                "method run plan generated from real scene artifacts",
                "local run output with provenance",
                "run manifest",
                "validated repo attempt note with --require-output",
            ],
        },
        "files": {
            "source_index": file_record(args.source_index),
            "baseline_config": file_record(args.baseline_config),
        },
        "provenance": build_provenance(
            script_path=__file__,
            inputs=[args.source_index, args.baseline_config],
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"packet_status": "ready" if not errors else "blocked"},
        ),
    }
    return report, errors


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# First-Wave Baseline Readiness Packets",
        "",
        f"Date: {report['date']}",
        f"Packet status: {report['packet_status']}",
        f"Baseline config version: {report['baseline_config_version']}",
        "",
        "## Claim Policy",
        "",
        report["claim_policy"]["readiness_packet_claim"],
        "",
        "Method claims require:",
    ]
    lines.extend(f"- {item}" for item in report["claim_policy"]["method_claim_requires"])
    lines.extend(
        [
            "",
            "## Summary",
            "",
            f"- Method order: {', '.join(report['method_order'])}",
            f"- Source-index status: {report['source_index_summary']['validation_status']}",
            f"- First-wave sources: {', '.join(report['source_index_summary']['first_wave_sources'])}",
            f"- Blocked sources in source index: {', '.join(report['source_index_summary']['currently_blocked_sources']) or 'none'}",
            "",
            "## Packets",
            "",
            "| Method | Packet Status | Execution Status | Main Blockers |",
            "|---|---|---|---|",
        ]
    )
    for packet in report["packets"]:
        lines.append(
            f"| {packet['display_name']} | {packet['packet_status']} | {packet['execution_status']} | "
            f"{'; '.join(packet['blocking_conditions'])} |"
        )
    for packet in report["packets"]:
        lines.extend(
            [
                "",
                f"## {packet['display_name']}",
                "",
                f"- Method ID: {packet['method_id']}",
                f"- Source decision: {packet['source_decision']}",
                f"- Claim boundary: {packet['claim_boundary']}",
                f"- Source boundary: {packet['source_claim_boundary']}",
                f"- Sources: {', '.join(packet['source_urls'])}",
                "",
                "### Minimum Output Requirements",
                "",
            ]
        )
        lines.extend(f"- {item}" for item in packet["minimum_output_requirements"])
        lines.extend(["", "### Required Record Fields", ""])
        lines.extend(f"- {item}" for item in packet["required_record_fields"])
        lines.extend(["", "### Command Templates", ""])
        for group, commands in packet["commands"].items():
            lines.extend([f"#### {group}", "", "```bash", *commands, "```", ""])
    if report["validation_errors"]:
        lines.extend(["", "## Validation Errors", ""])
        lines.extend(f"- {error}" for error in report["validation_errors"])
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    try:
        source_index = load_json_object(Path(args.source_index))
        baseline_config = load_json_object(Path(args.baseline_config))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    report, errors = build_report(args, source_index, baseline_config)
    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(report, f, indent=2)
    if args.output_md:
        output_md = Path(args.output_md)
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(report))

    print(f"Wrote first-wave readiness packets: {output_json}")
    if args.output_md:
        print(f"Wrote first-wave readiness Markdown: {args.output_md}")
    print(f"Packet status: {report['packet_status']}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
