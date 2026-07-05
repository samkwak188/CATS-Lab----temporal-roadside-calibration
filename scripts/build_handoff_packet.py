#!/usr/bin/env python3
"""Build a mentor-facing handoff packet index for a scene."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys
from typing import Any

from provenance import build_provenance, file_record


FIELD_RE = re.compile(r"^([A-Za-z0-9 /._-]+):\s*(.*)$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a scene handoff packet JSON/Markdown index.")
    parser.add_argument("--scene-id", required=True, help="Scene identifier for the packet.")
    parser.add_argument("--output-json", required=True, help="Output handoff packet JSON path.")
    parser.add_argument("--output-md", default="", help="Optional Markdown packet path.")
    parser.add_argument("--scene-card", default="", help="Scene-card JSON path.")
    parser.add_argument("--frame-manifest", default="", help="Frame manifest JSON path.")
    parser.add_argument("--readiness-report", default="", help="Scene readiness report JSON path.")
    parser.add_argument("--visual-review", default="", help="Visual-review note path.")
    parser.add_argument("--homography-results", nargs="*", default=[], help="Homography result JSON paths.")
    parser.add_argument("--stability-result", default="", help="Temporal stability result JSON path.")
    parser.add_argument("--trajectory-sensitivity", default="", help="Trajectory sensitivity JSON path.")
    parser.add_argument("--comparison-readiness", default="", help="Comparison-readiness report JSON path.")
    parser.add_argument("--external-run-plans", nargs="*", default=[], help="External baseline run-plan JSON paths.")
    parser.add_argument("--repo-attempt-notes", nargs="*", default=[], help="Repo attempt note paths.")
    parser.add_argument("--run-manifests", nargs="*", default=[], help="Run manifest JSON paths.")
    parser.add_argument("--result-summary", default="", help="Result summary Markdown path.")
    parser.add_argument("--evidence-ledger", default="research/evidence_ledger.md", help="Evidence ledger path.")
    parser.add_argument("--benchmark-protocol", default="research/benchmark_protocol.md", help="Benchmark protocol path.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Packet date.")
    return parser.parse_args()


def load_json_object(path: Path) -> dict[str, Any] | None:
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def parse_markdown_fields(path: Path) -> dict[str, str]:
    try:
        text = path.read_text()
    except OSError:
        return {}
    fields: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            fields[match.group(1).strip()] = match.group(2).strip()
    return fields


def artifact_record(label: str, path_text: str, required: bool = False) -> dict[str, Any]:
    record = {
        "label": label,
        "required": required,
        "path": path_text,
        "provided": bool(path_text),
        "file": file_record(path_text) if path_text else None,
    }
    if path_text and record["file"] is not None:
        record["exists"] = bool(record["file"].get("exists"))
    else:
        record["exists"] = False
    return record


def records_for(label: str, paths: list[str], required: bool = False) -> list[dict[str, Any]]:
    if not paths:
        return []
    return [artifact_record(label, path, required=required) for path in paths]


def extract_readiness_summary(path_text: str) -> dict[str, Any]:
    if not path_text:
        return {
            "available": False,
            "claim_level": 1,
            "wording": "No readiness report provided; only local tooling/readiness evidence can be claimed.",
            "missing_for_next_level": ["scene readiness report"],
            "overall_status": "missing",
        }
    path = Path(path_text)
    data = load_json_object(path)
    if data is None:
        return {
            "available": False,
            "claim_level": 1,
            "wording": "Readiness report was provided but could not be parsed.",
            "missing_for_next_level": ["parseable readiness report"],
            "overall_status": "unreadable",
        }
    claim = data.get("claim_ceiling", {})
    if not isinstance(claim, dict):
        claim = {}
    return {
        "available": True,
        "claim_level": claim.get("level", 1),
        "wording": claim.get("wording", "Readiness report did not provide claim wording."),
        "missing_for_next_level": claim.get("missing_for_next_level", []),
        "overall_status": data.get("overall_status"),
    }


def extract_visual_summary(path_text: str) -> dict[str, Any]:
    if not path_text:
        return {"available": False, "decision": "missing", "allowed_claim_level": None}
    fields = parse_markdown_fields(Path(path_text))
    return {
        "available": bool(fields),
        "decision": fields.get("Accept / revise / reject", "unreadable"),
        "allowed_claim_level": fields.get("Allowed claim level"),
        "claim_wording": fields.get("Claim wording"),
        "failure_modes": fields.get("Failure modes"),
        "required_follow_up": fields.get("Required follow-up"),
    }


def packet_status(artifacts: dict[str, list[dict[str, Any]]], readiness: dict[str, Any]) -> tuple[str, list[str]]:
    missing: list[str] = []
    for group_name in ["scene", "frames", "readiness"]:
        for record in artifacts[group_name]:
            if record["required"] and not record["exists"]:
                missing.append(record["label"])
    if missing:
        return "missing_core_artifacts", missing
    if not readiness.get("available"):
        return "partial_no_readiness_report", ["parseable readiness report"]
    return "ready_for_review", []


def recommended_actions(
    status: str,
    readiness: dict[str, Any],
    visual: dict[str, Any],
    artifact_counts: dict[str, int],
) -> list[str]:
    actions: list[str] = []
    if status != "ready_for_review":
        actions.append("Complete scene card, frame manifest, and readiness report before mentor review.")
    if not visual.get("available") and artifact_counts["geometry_outputs"] > 0:
        actions.append("Add and validate a visual-review note before geometry claims.")
    if readiness.get("missing_for_next_level"):
        actions.extend(f"Missing for next claim level: {item}" for item in readiness["missing_for_next_level"])
    if artifact_counts["run_manifests"] == 0:
        actions.append("Record run manifests for output-producing commands.")
    if artifact_counts["repo_attempt_notes"] == 0:
        actions.append("Add validated repo attempt notes before learned-baseline comparison claims.")
    if not actions:
        actions.append("Review packet artifacts, then decide whether to proceed to method comparison or revise artifacts.")
    return actions


def gather_input_paths(args: argparse.Namespace) -> list[str]:
    paths = [
        args.scene_card,
        args.frame_manifest,
        args.readiness_report,
        args.visual_review,
        args.stability_result,
        args.trajectory_sensitivity,
        args.comparison_readiness,
        args.result_summary,
        args.evidence_ledger,
        args.benchmark_protocol,
    ]
    paths.extend(args.homography_results)
    paths.extend(args.external_run_plans)
    paths.extend(args.repo_attempt_notes)
    paths.extend(args.run_manifests)
    return [path for path in paths if path]


def render_markdown(packet: dict[str, Any]) -> str:
    lines = [
        f"# Scene Handoff Packet: {packet['scene_id']}",
        "",
        f"Date: {packet['date']}",
        f"Packet status: {packet['packet_status']}",
        f"Claim ceiling: Level {packet['claim_summary']['claim_level']}",
        f"Claim wording: {packet['claim_summary']['wording']}",
        "",
        "## Artifact Index",
        "",
        "| Group | Label | Required | Exists | Path |",
        "|---|---|---:|---:|---|",
    ]
    for group, records in packet["artifacts"].items():
        for record in records:
            lines.append(
                f"| {group} | {record['label']} | {str(record['required']).lower()} | "
                f"{str(record['exists']).lower()} | {record['path']} |"
            )
    lines.extend(["", "## Visual Review", ""])
    visual = packet["visual_review_summary"]
    lines.append(f"- Available: {visual['available']}")
    lines.append(f"- Decision: {visual['decision']}")
    if visual.get("allowed_claim_level") is not None:
        lines.append(f"- Allowed claim level: {visual['allowed_claim_level']}")
    lines.extend(["", "## Missing Core Artifacts", ""])
    if packet["missing_core_artifacts"]:
        lines.extend(f"- {item}" for item in packet["missing_core_artifacts"])
    else:
        lines.append("- None.")
    lines.extend(["", "## Recommended Actions", ""])
    lines.extend(f"- {item}" for item in packet["recommended_actions"])
    lines.extend(
        [
            "",
            "## Review Note",
            "",
            "This packet is an index and claim summary. It does not replace validators, run manifests, visual review, or source-specific method notes.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    artifacts = {
        "scene": [artifact_record("scene card", args.scene_card, required=True)],
        "frames": [artifact_record("frame manifest", args.frame_manifest, required=True)],
        "readiness": [artifact_record("readiness report", args.readiness_report, required=True)],
        "visual_review": [artifact_record("visual review", args.visual_review)],
        "geometry_outputs": records_for("homography result", args.homography_results),
        "stability_outputs": [artifact_record("stability result", args.stability_result)] if args.stability_result else [],
        "trajectory_outputs": [
            artifact_record("trajectory sensitivity", args.trajectory_sensitivity)
        ]
        if args.trajectory_sensitivity
        else [],
        "comparison_readiness": [
            artifact_record("comparison readiness", args.comparison_readiness)
        ]
        if args.comparison_readiness
        else [],
        "external_run_plans": records_for("external run plan", args.external_run_plans),
        "repo_attempt_notes": records_for("repo attempt note", args.repo_attempt_notes),
        "run_manifests": records_for("run manifest", args.run_manifests),
        "summaries": [artifact_record("result summary", args.result_summary)] if args.result_summary else [],
        "governance": [
            artifact_record("evidence ledger", args.evidence_ledger),
            artifact_record("benchmark protocol", args.benchmark_protocol),
        ],
    }
    readiness = extract_readiness_summary(args.readiness_report)
    visual = extract_visual_summary(args.visual_review)
    status, missing_core = packet_status(artifacts, readiness)
    artifact_counts = {
        "geometry_outputs": len([record for record in artifacts["geometry_outputs"] if record["exists"]]),
        "repo_attempt_notes": len([record for record in artifacts["repo_attempt_notes"] if record["exists"]]),
        "run_manifests": len([record for record in artifacts["run_manifests"] if record["exists"]]),
    }
    packet = {
        "date": args.date,
        "scene_id": args.scene_id,
        "packet_status": status,
        "missing_core_artifacts": missing_core,
        "claim_summary": readiness,
        "visual_review_summary": visual,
        "artifact_counts": artifact_counts,
        "artifacts": artifacts,
        "recommended_actions": recommended_actions(status, readiness, visual, artifact_counts),
        "provenance": build_provenance(
            __file__,
            inputs=gather_input_paths(args),
            declared_outputs=[args.output_json, args.output_md] if args.output_md else [args.output_json],
            extra={"scene_id": args.scene_id, "packet_status": status},
        ),
    }

    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(packet, f, indent=2)
    if args.output_md:
        output_md = Path(args.output_md)
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(packet))

    print(f"Wrote handoff packet: {output_json}")
    if args.output_md:
        print(f"Wrote handoff Markdown: {args.output_md}")
    print(f"Packet status: {status}")
    print(f"Claim ceiling: Level {readiness['claim_level']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
