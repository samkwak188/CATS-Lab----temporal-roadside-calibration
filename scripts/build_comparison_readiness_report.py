#!/usr/bin/env python3
"""Build a readiness report for comparing local and external calibration outputs."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance, file_record


FIRST_WAVE_METHODS = ["geocalib", "anycalib", "deep_vp"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a comparison-readiness report.")
    parser.add_argument("--scene-id", required=True, help="Scene ID to evaluate.")
    parser.add_argument("--scene-intake-bundle", default="", help="Scene-intake bundle JSON.")
    parser.add_argument("--scene-card", default="", help="Scene-card JSON.")
    parser.add_argument("--frame-manifest", default="", help="Frame extraction manifest JSON.")
    parser.add_argument("--readiness-report", default="", help="Scene readiness report JSON.")
    parser.add_argument("--handoff-packet", default="", help="Scene handoff packet JSON.")
    parser.add_argument("--visual-review", default="", help="Validated visual-review Markdown note.")
    parser.add_argument("--homography-points", default="", help="Validated homography annotation JSON.")
    parser.add_argument("--homography-results", nargs="*", default=[], help="Local homography result JSON files.")
    parser.add_argument("--stability-result", default="", help="Temporal stability result JSON.")
    parser.add_argument("--trajectory-sensitivity", default="", help="Trajectory sensitivity result JSON.")
    parser.add_argument("--result-summary", default="", help="Comparison or calibration summary Markdown.")
    parser.add_argument(
        "--repo-attempt-packets",
        nargs="*",
        default=[],
        help="Completed external repo-attempt packet JSON files.",
    )
    parser.add_argument("--output-json", required=True, help="Output report JSON.")
    parser.add_argument("--output-md", default="", help="Optional output report Markdown.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Report date.")
    return parser.parse_args()


def compact_date(date_text: str) -> str:
    return date_text.replace("-", "")


def default_paths(args: argparse.Namespace) -> dict[str, Any]:
    scene = args.scene_id
    day = compact_date(args.date)
    repo_packets = args.repo_attempt_packets or [
        f"research/results/{scene}_{method}_repo_attempt_packet_{day}.json" for method in FIRST_WAVE_METHODS
    ]
    return {
        "scene_intake_bundle": args.scene_intake_bundle or f"research/results/{scene}_intake_bundle.json",
        "scene_card": args.scene_card or f"data/scenes/{scene}.json",
        "frame_manifest": args.frame_manifest or f"data/frames/{scene}/manifest.json",
        "readiness_report": args.readiness_report or f"research/results/{scene}_readiness_report.json",
        "handoff_packet": args.handoff_packet or f"research/results/{scene}_handoff_packet.json",
        "visual_review": args.visual_review or f"research/results/{scene}_visual_review_{day}.md",
        "homography_points": args.homography_points or f"data/annotations/{scene}.json",
        "homography_results": args.homography_results,
        "stability_result": args.stability_result or f"outputs/homography/{scene}_stability.json",
        "trajectory_sensitivity": args.trajectory_sensitivity
        or f"outputs/trajectory_sensitivity/{scene}_sensitivity.json",
        "result_summary": args.result_summary or f"research/results/{scene}_comparison_summary.md",
        "repo_attempt_packets": repo_packets,
    }


def load_json_object(path: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        return None, str(exc)
    if not isinstance(data, dict):
        return None, "JSON root is not an object"
    return data, None


def status_ready(status: str) -> bool:
    return status == "ready"


def artifact(label: str, path_text: str, required: bool = True) -> dict[str, Any]:
    return {
        "label": label,
        "path": path_text,
        "required": required,
        "file": file_record(path_text),
    }


def json_artifact(label: str, path_text: str, required_keys: list[str], required: bool = True) -> dict[str, Any]:
    record = artifact(label, path_text, required)
    errors: list[str] = []
    data: dict[str, Any] | None = None
    if not path_text:
        errors.append("path not provided")
    elif not Path(path_text).exists():
        errors.append("path does not exist")
    else:
        data, error = load_json_object(Path(path_text))
        if error:
            errors.append(error)
        elif data is not None:
            for key in required_keys:
                if key not in data:
                    errors.append(f"missing key: {key}")
    record["json_status"] = "ready" if not errors else "blocked"
    record["errors"] = errors
    return record


def path_records(paths: list[str], label: str, required_keys: list[str]) -> list[dict[str, Any]]:
    return [json_artifact(label, path, required_keys) for path in paths]


def gate(name: str, records: list[dict[str, Any]], summary_ready: str, summary_blocked: str) -> dict[str, Any]:
    missing = []
    errors = []
    for record in records:
        file_info = record.get("file") or {}
        if record.get("required") and not file_info.get("exists"):
            missing.append(record["label"])
        errors.extend(f"{record['label']}: {error}" for error in record.get("errors", []))
    status = "ready" if not missing and not errors and records else "blocked"
    return {
        "name": name,
        "status": status,
        "summary": summary_ready if status_ready(status) else summary_blocked,
        "missing": missing,
        "errors": errors,
        "artifacts": records,
    }


def external_packet_records(paths: list[str], scene_id: str, frame_manifest: str) -> tuple[list[dict[str, Any]], list[str]]:
    records: list[dict[str, Any]] = []
    ready_methods: list[str] = []
    for path in paths:
        record = json_artifact(
            "repo attempt packet",
            path,
            ["packet_type", "packet_status", "method_id", "scene_id", "artifact_paths", "claim_policy"],
        )
        method_id = None
        if record["json_status"] == "ready":
            data, _ = load_json_object(Path(path))
            if data is not None:
                method_id = data.get("method_id")
                record["method_id"] = method_id
                record["packet_status"] = data.get("packet_status")
                record["packet_scene_id"] = data.get("scene_id")
                if data.get("packet_type") != "external_repo_attempt_packet":
                    record["errors"].append("packet_type is not external_repo_attempt_packet")
                if data.get("scene_id") != scene_id:
                    record["errors"].append("scene_id does not match report")
                artifact_paths = data.get("artifact_paths")
                if not isinstance(artifact_paths, dict):
                    record["errors"].append("artifact_paths is missing")
                elif artifact_paths.get("frame_manifest") != frame_manifest:
                    record["errors"].append("packet frame manifest does not match comparison frame manifest")
                if data.get("packet_status") != "ready_for_completed_validation":
                    record["errors"].append("packet is not ready_for_completed_validation")
                if not record["errors"] and isinstance(method_id, str):
                    ready_methods.append(method_id)
        records.append(record)
    return records, ready_methods


def comparison_status(gates: dict[str, dict[str, Any]]) -> str:
    if gates["scene_evidence"]["status"] != "ready":
        return "blocked_missing_scene_evidence"
    if gates["local_geometry_control"]["status"] != "ready":
        return "blocked_missing_local_geometry"
    if gates["visual_review"]["status"] != "ready":
        return "blocked_missing_visual_review"
    if gates["temporal_stability"]["status"] != "ready":
        return "blocked_missing_temporal_stability"
    if gates["downstream_sensitivity"]["status"] != "ready":
        return "blocked_missing_downstream_sensitivity"
    if gates["external_attempt_packets"]["status"] != "ready":
        return "blocked_missing_completed_external_attempts"
    if gates["comparison_summary"]["status"] != "ready":
        return "blocked_missing_comparison_summary"
    return "ready_for_method_comparison"


def claim_policy(status: str, ready_methods: list[str]) -> dict[str, Any]:
    if status == "ready_for_method_comparison":
        return {
            "claim_level": 5,
            "allowed_wording": "Completed external baseline outputs may be compared against local geometry, visual review, temporal stability, and downstream sensitivity evidence on the same scene.",
            "forbidden_wording": "Do not claim reproduction quality, superiority, metric traffic analytics, or AV-like inference without the next claim-level evidence.",
            "ready_external_methods": ready_methods,
        }
    return {
        "claim_level": 0,
        "allowed_wording": "Comparison-readiness planning or blocked-gate evidence only.",
        "forbidden_wording": "Do not compare, rank, or describe external outputs as mentor-ready while any comparison gate is blocked.",
        "ready_external_methods": ready_methods,
    }


def validation_commands(report_path: str) -> list[str]:
    return [
        f"python3 scripts/validate_comparison_readiness_report.py --report {report_path}",
        f"python3 scripts/validate_comparison_readiness_report.py --report {report_path} --require-comparison",
    ]


def gather_inputs(paths: dict[str, Any]) -> list[str]:
    inputs = [
        paths["scene_intake_bundle"],
        paths["scene_card"],
        paths["frame_manifest"],
        paths["readiness_report"],
        paths["handoff_packet"],
        paths["visual_review"],
        paths["homography_points"],
        paths["stability_result"],
        paths["trajectory_sensitivity"],
        paths["result_summary"],
    ]
    inputs.extend(paths["homography_results"])
    inputs.extend(paths["repo_attempt_packets"])
    return [path for path in inputs if path]


def build_report(args: argparse.Namespace) -> dict[str, Any]:
    paths = default_paths(args)
    scene_records = [
        json_artifact("scene intake bundle", paths["scene_intake_bundle"], []),
        json_artifact("scene card", paths["scene_card"], []),
        json_artifact("frame manifest", paths["frame_manifest"], []),
        json_artifact("scene readiness report", paths["readiness_report"], ["claim_ceiling"]),
        json_artifact("handoff packet", paths["handoff_packet"], ["packet_status", "claim_summary"]),
    ]
    homography_result_paths = paths["homography_results"] or [""]
    homography_records = path_records(
        [paths["homography_points"]],
        "homography annotations",
        ["image_points", "world_points"],
    ) + path_records(
        homography_result_paths,
        "homography result",
        ["homography_img_to_world", "mean_reprojection_error_world_units", "provenance"],
    )
    visual_records = [artifact("visual review", paths["visual_review"])]
    stability_records = [
        json_artifact(
            "temporal stability result",
            paths["stability_result"],
            ["per_result_vs_reference", "consecutive_drift", "provenance"],
        )
    ]
    trajectory_records = [
        json_artifact(
            "trajectory sensitivity result",
            paths["trajectory_sensitivity"],
            ["homography_analyses", "sensitivity_vs_reference", "provenance"],
        )
    ]
    external_records, ready_methods = external_packet_records(
        paths["repo_attempt_packets"],
        args.scene_id,
        paths["frame_manifest"],
    )
    summary_records = [artifact("comparison summary", paths["result_summary"])]

    gates = {
        "scene_evidence": gate(
            "scene_evidence",
            scene_records,
            "Scene intake, scene card, frame manifest, readiness report, and handoff packet are present.",
            "Scene evidence is incomplete.",
        ),
        "local_geometry_control": gate(
            "local_geometry_control",
            homography_records,
            "At least one local homography control exists with provenance.",
            "Validated homography annotations and a local homography control are required before external output comparison.",
        ),
        "visual_review": gate(
            "visual_review",
            visual_records,
            "Visual review note is present.",
            "Visual review note is missing.",
        ),
        "temporal_stability": gate(
            "temporal_stability",
            stability_records,
            "Temporal stability result is present with provenance.",
            "Temporal stability evidence is missing or incomplete.",
        ),
        "downstream_sensitivity": gate(
            "downstream_sensitivity",
            trajectory_records,
            "Downstream trajectory sensitivity result is present with provenance.",
            "Downstream trajectory sensitivity evidence is missing or incomplete.",
        ),
        "external_attempt_packets": gate(
            "external_attempt_packets",
            external_records,
            "External attempt packet set is complete for the selected methods.",
            "One or more external attempt packets are missing or incomplete.",
        ),
        "comparison_summary": gate(
            "comparison_summary",
            summary_records,
            "Comparison summary is present.",
            "Comparison summary is missing.",
        ),
    }
    status = comparison_status(gates)
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None
    return {
        "date": args.date,
        "report_type": "comparison_readiness_report",
        "scene_id": args.scene_id,
        "comparison_status": status,
        "selected_external_methods": ready_methods,
        "gates": gates,
        "claim_policy": claim_policy(status, ready_methods),
        "validation_commands": validation_commands(args.output_json),
        "provenance": build_provenance(
            script_path=__file__,
            inputs=gather_inputs(paths),
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"scene_id": args.scene_id, "comparison_status": status},
        ),
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Comparison Readiness Report",
        "",
        f"Date: {report['date']}",
        f"Scene ID: {report['scene_id']}",
        f"Comparison status: {report['comparison_status']}",
        f"Claim level: {report['claim_policy']['claim_level']}",
        "",
        "## Claim Policy",
        "",
        f"- Allowed wording: {report['claim_policy']['allowed_wording']}",
        f"- Forbidden wording: {report['claim_policy']['forbidden_wording']}",
        f"- Ready external methods: {', '.join(report['selected_external_methods']) or 'none'}",
        "",
        "## Gates",
        "",
        "| Gate | Status | Summary |",
        "|---|---|---|",
    ]
    for gate_info in report["gates"].values():
        lines.append(f"| {gate_info['name']} | {gate_info['status']} | {gate_info['summary']} |")
    for gate_info in report["gates"].values():
        lines.extend(["", f"## {gate_info['name']}", ""])
        if gate_info["missing"]:
            lines.append("Missing:")
            lines.extend(f"- {item}" for item in gate_info["missing"])
        if gate_info["errors"]:
            lines.append("Errors:")
            lines.extend(f"- {item}" for item in gate_info["errors"])
        if not gate_info["missing"] and not gate_info["errors"]:
            lines.append("No missing artifacts or schema errors reported.")
    lines.extend(["", "## Validation Commands", "", "```bash", *report["validation_commands"], "```", ""])
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    report = build_report(args)
    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(report, f, indent=2)
    if args.output_md:
        output_md = Path(args.output_md)
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(report))
    print(f"Wrote comparison-readiness report: {output_json}")
    if args.output_md:
        print(f"Wrote comparison-readiness Markdown: {args.output_md}")
    print(f"Comparison status: {report['comparison_status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
