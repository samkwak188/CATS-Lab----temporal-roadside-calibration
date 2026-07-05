#!/usr/bin/env python3
"""Plan the post-approval scene ingestion command sequence."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
from typing import Any

from provenance import build_provenance, file_record


ROOT = Path(__file__).resolve().parents[1]
FIELD_RE = re.compile(r"^([A-Za-z0-9 /._-]+):\s*(.*)$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Write the ordered command plan for approved scene ingestion."
    )
    parser.add_argument("--access-review", required=True, help="Approved access-review note path.")
    parser.add_argument("--scene-id", required=True, help="Scene identifier for the planned workflow.")
    parser.add_argument("--storage-path", required=True, help="Approved local video path.")
    parser.add_argument("--output-json", required=True, help="Output workflow-plan JSON path.")
    parser.add_argument("--output-md", default="", help="Optional workflow-plan Markdown path.")
    parser.add_argument("--scene-card", default="", help="Scene-card JSON path.")
    parser.add_argument("--scene-card-plan-json", default="", help="Scene-card registration-plan JSON path.")
    parser.add_argument("--scene-card-plan-md", default="", help="Scene-card registration-plan Markdown path.")
    parser.add_argument("--frames-dir", default="", help="Directory for extracted frames.")
    parser.add_argument("--frame-manifest", default="", help="Frame manifest JSON path.")
    parser.add_argument("--readiness-json", default="", help="Scene readiness report JSON path.")
    parser.add_argument("--readiness-md", default="", help="Scene readiness report Markdown path.")
    parser.add_argument("--handoff-json", default="", help="Handoff packet JSON path.")
    parser.add_argument("--handoff-md", default="", help="Handoff packet Markdown path.")
    parser.add_argument("--bundle-json", default="", help="Scene-intake bundle JSON path.")
    parser.add_argument("--bundle-md", default="", help="Scene-intake bundle Markdown path.")
    parser.add_argument("--run-manifest", default="", help="Workflow execution run-manifest path.")
    parser.add_argument("--checksum", default="", help="Optional checksum passed to scene-card generation.")
    parser.add_argument("--every-n-frames", type=int, default=60, help="Frame extraction interval.")
    parser.add_argument("--max-frames", type=int, default=20, help="Frame extraction cap; 0 means no cap.")
    parser.add_argument(
        "--overwrite-existing-frames",
        action="store_true",
        help="Include --overwrite in the frame extraction command.",
    )
    parser.add_argument("--date", default=date.today().isoformat(), help="Plan date.")
    return parser.parse_args()


def default_paths(args: argparse.Namespace) -> dict[str, str]:
    scene_id = args.scene_id
    frames_dir = args.frames_dir or f"data/frames/{scene_id}"
    return {
        "scene_card": args.scene_card or f"data/scenes/{scene_id}.json",
        "scene_card_plan_json": args.scene_card_plan_json
        or f"research/results/{scene_id}_scene_card_plan.json",
        "scene_card_plan_md": args.scene_card_plan_md
        or f"research/results/{scene_id}_scene_card_plan.md",
        "frames_dir": frames_dir,
        "frame_manifest": args.frame_manifest or f"{frames_dir}/manifest.json",
        "readiness_json": args.readiness_json or f"research/results/{scene_id}_readiness_report.json",
        "readiness_md": args.readiness_md or f"research/results/{scene_id}_readiness_report.md",
        "handoff_json": args.handoff_json or f"research/results/{scene_id}_handoff_packet.json",
        "handoff_md": args.handoff_md or f"research/results/{scene_id}_handoff_packet.md",
        "bundle_json": args.bundle_json or f"research/results/{scene_id}_intake_bundle.json",
        "bundle_md": args.bundle_md or f"research/results/{scene_id}_intake_bundle.md",
        "run_manifest": args.run_manifest
        or f"research/run_manifests/{scene_id}_post_approval_workflow_manifest.json",
    }


def run_access_validator(path: str) -> dict[str, Any]:
    display_command = [
        "python3",
        "scripts/validate_access_review_note.py",
        "--note",
        path,
        "--require-approved",
    ]
    result = subprocess.run(
        [
            sys.executable,
            "scripts/validate_access_review_note.py",
            "--note",
            path,
            "--require-approved",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return {
        "command": display_command,
        "returncode": result.returncode,
        "passed": result.returncode == 0,
        "stdout": result.stdout.splitlines(),
        "stderr": result.stderr.splitlines(),
    }


def parse_access_fields(path: Path) -> dict[str, str]:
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


def shell_join(command: list[str]) -> str:
    return " ".join(shlex.quote(part) for part in command)


def make_step(
    step_id: str,
    purpose: str,
    command: list[str],
    requires: list[str],
    produces: list[str],
    claim_gate: str,
    enabled: bool,
    blocked_by: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "step_id": step_id,
        "purpose": purpose,
        "enabled": enabled,
        "blocked_by": blocked_by or [],
        "command": command,
        "shell": shell_join(command),
        "requires": requires,
        "produces": produces,
        "claim_gate": claim_gate,
    }


def build_commands(
    args: argparse.Namespace,
    paths: dict[str, str],
    full_sequence_enabled: bool,
    blocked_by: list[str],
) -> list[dict[str, Any]]:
    scene_card_cmd = [
        "python3",
        "scripts/build_scene_card_from_access_review.py",
        "--access-review",
        args.access_review,
        "--scene-id",
        args.scene_id,
        "--storage-path",
        args.storage_path,
        "--output-card",
        paths["scene_card"],
        "--output-plan-json",
        paths["scene_card_plan_json"],
        "--output-plan-md",
        paths["scene_card_plan_md"],
        "--date",
        args.date,
    ]
    if args.checksum:
        scene_card_cmd.extend(["--checksum", args.checksum])

    extract_cmd = [
        "python3",
        "scripts/extract_frames.py",
        "--video",
        args.storage_path,
        "--out-dir",
        paths["frames_dir"],
        "--every-n-frames",
        str(args.every_n_frames),
        "--max-frames",
        str(args.max_frames),
    ]
    if args.overwrite_existing_frames:
        extract_cmd.append("--overwrite")

    commands = [
        make_step(
            "01_validate_access_review",
            "Confirm the source review is approved for download, scene-card registration, and frame extraction.",
            [
                "python3",
                "scripts/validate_access_review_note.py",
                "--note",
                args.access_review,
                "--require-approved",
            ],
            [args.access_review],
            [],
            "Access approval gate. No scene work may proceed unless this passes.",
            True,
        ),
        make_step(
            "02_generate_scene_card",
            "Generate the canonical scene card and registration plan from the approved access review.",
            scene_card_cmd,
            [args.access_review, args.storage_path],
            [paths["scene_card"], paths["scene_card_plan_json"], paths["scene_card_plan_md"]],
            "Scene registration gate. The generated card still requires strict validation.",
            full_sequence_enabled,
            blocked_by,
        ),
        make_step(
            "03_validate_scene_card_strict",
            "Validate required scene metadata, storage, and checksum before frame extraction.",
            [
                "python3",
                "scripts/validate_scene_card.py",
                "--card",
                paths["scene_card"],
                "--require-storage",
                "--strict",
            ],
            [paths["scene_card"], args.storage_path],
            [],
            "Strict scene-card gate. Frame extraction must not start until this passes.",
            full_sequence_enabled,
            blocked_by,
        ),
        make_step(
            "04_extract_frames",
            "Extract a bounded, hashable frame set from the approved source video.",
            extract_cmd,
            [args.storage_path, paths["scene_card"]],
            [paths["frame_manifest"], f"{paths['frames_dir']}/manifest.csv"],
            "Frame provenance gate. The manifest becomes evidence only if hashes and source metadata are present.",
            full_sequence_enabled,
            blocked_by,
        ),
        make_step(
            "05_build_readiness_report",
            "Build the scene readiness report and current claim ceiling.",
            [
                "python3",
                "scripts/build_scene_readiness_report.py",
                "--scene-card",
                paths["scene_card"],
                "--frame-manifest",
                paths["frame_manifest"],
                "--output-json",
                paths["readiness_json"],
                "--output-md",
                paths["readiness_md"],
                "--date",
                args.date,
            ],
            [paths["scene_card"], paths["frame_manifest"]],
            [paths["readiness_json"], paths["readiness_md"]],
            "Readiness gate. The report states the maximum claim level before method comparison.",
            full_sequence_enabled,
            blocked_by,
        ),
        make_step(
            "06_build_handoff_packet",
            "Build the mentor-facing artifact index and claim-summary packet.",
            [
                "python3",
                "scripts/build_handoff_packet.py",
                "--scene-id",
                args.scene_id,
                "--scene-card",
                paths["scene_card"],
                "--frame-manifest",
                paths["frame_manifest"],
                "--readiness-report",
                paths["readiness_json"],
                "--output-json",
                paths["handoff_json"],
                "--output-md",
                paths["handoff_md"],
                "--date",
                args.date,
            ],
            [paths["scene_card"], paths["frame_manifest"], paths["readiness_json"]],
            [paths["handoff_json"], paths["handoff_md"]],
            "Handoff gate. The packet indexes evidence but does not create a higher claim level.",
            full_sequence_enabled,
            blocked_by,
        ),
        make_step(
            "07_validate_scene_intake_bundle",
            "Validate the full approved-access, scene-card, frame, readiness, and handoff bundle.",
            [
                "python3",
                "scripts/validate_scene_intake_bundle.py",
                "--scene-id",
                args.scene_id,
                "--access-review",
                args.access_review,
                "--scene-card",
                paths["scene_card"],
                "--frame-manifest",
                paths["frame_manifest"],
                "--readiness-report",
                paths["readiness_json"],
                "--handoff-packet",
                paths["handoff_json"],
                "--require-handoff",
                "--output-json",
                paths["bundle_json"],
                "--output-md",
                paths["bundle_md"],
                "--date",
                args.date,
            ],
            [args.access_review, paths["scene_card"], paths["frame_manifest"], paths["readiness_json"], paths["handoff_json"]],
            [paths["bundle_json"], paths["bundle_md"]],
            "Bundle exit gate. Method comparison should not start unless this passes.",
            full_sequence_enabled,
            blocked_by,
        ),
        make_step(
            "08_record_execution_manifest",
            "Record the completed execution trail after the previous commands pass.",
            [
                "python3",
                "scripts/record_run_manifest.py",
                "--output",
                paths["run_manifest"],
                "--command",
                f"post-approval scene workflow execution for {args.scene_id}",
                "--exit-code",
                "0",
                "--inputs",
                args.access_review,
                args.storage_path,
                paths["scene_card"],
                paths["frame_manifest"],
                paths["readiness_json"],
                paths["handoff_json"],
                paths["bundle_json"],
                "--outputs",
                paths["scene_card"],
                paths["frame_manifest"],
                paths["readiness_json"],
                paths["handoff_json"],
                paths["bundle_json"],
                paths["run_manifest"],
                "--notes",
                f"Post-approval scene workflow completed for {args.scene_id}",
            ],
            [args.access_review, args.storage_path, paths["bundle_json"]],
            [paths["run_manifest"]],
            "Execution provenance gate. Record only after the workflow has actually run successfully.",
            full_sequence_enabled,
            blocked_by,
        ),
    ]
    return commands


def workflow_status(
    access_validation: dict[str, Any],
    storage_path: Path,
    every_n_frames: int,
    max_frames: int,
) -> tuple[str, str, list[str]]:
    if every_n_frames <= 0:
        return "invalid_arguments", "--every-n-frames must be positive", ["invalid frame interval"]
    if max_frames < 0:
        return "invalid_arguments", "--max-frames must be non-negative", ["invalid frame cap"]
    if not access_validation["passed"]:
        return (
            "blocked_access_review",
            "The access review does not pass --require-approved.",
            ["access review not approved"],
        )
    if not storage_path.exists():
        return "blocked_storage_missing", "The approved source path does not exist.", ["storage path missing"]
    if not storage_path.is_file():
        return (
            "blocked_storage_not_file",
            "The post-approval frame extractor requires a concrete source video file.",
            ["storage path is not a file"],
        )
    return "ready_to_execute", "Access and source-storage preflight gates passed.", []


def render_markdown(plan: dict[str, Any]) -> str:
    lines = [
        f"# Post-Approval Scene Workflow Plan: {plan['scene_id']}",
        "",
        f"Date: {plan['date']}",
        f"Workflow status: {plan['workflow_status']}",
        f"Status reason: {plan['status_reason']}",
        "",
        "This planner does not execute ingestion. Run commands in order and stop on the first failure.",
        "",
        "## Preflight",
        "",
        f"- Access review: {plan['access_review']['path']}",
        f"- Access validator passed: {str(plan['preflight']['access_review_validation']['passed']).lower()}",
        f"- Storage path: {plan['storage']['path']}",
        f"- Storage exists: {str(plan['storage']['exists']).lower()}",
        "",
        "## Command Sequence",
        "",
        "| Step | Enabled | Purpose | Produces |",
        "|---|---:|---|---|",
    ]
    for step in plan["commands"]:
        produces = ", ".join(step["produces"]) if step["produces"] else "none"
        lines.append(f"| {step['step_id']} | {str(step['enabled']).lower()} | {step['purpose']} | {produces} |")

    lines.extend(["", "## Commands", ""])
    for step in plan["commands"]:
        lines.extend(
            [
                f"### {step['step_id']}",
                "",
                f"Enabled: {str(step['enabled']).lower()}",
                f"Claim gate: {step['claim_gate']}",
            ]
        )
        if step["blocked_by"]:
            lines.append(f"Blocked by: {', '.join(step['blocked_by'])}")
        lines.extend(["", "```bash", step["shell"], "```", ""])
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    paths = default_paths(args)
    access_review = Path(args.access_review)
    storage_path = Path(args.storage_path)
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None

    access_validation = run_access_validator(args.access_review)
    status, reason, blocked_by = workflow_status(
        access_validation,
        storage_path,
        args.every_n_frames,
        args.max_frames,
    )
    full_sequence_enabled = status == "ready_to_execute"
    commands = build_commands(args, paths, full_sequence_enabled, blocked_by)
    access_fields = parse_access_fields(access_review)

    plan = {
        "date": args.date,
        "scene_id": args.scene_id,
        "workflow_status": status,
        "status_reason": reason,
        "execution_policy": {
            "planner_executes_commands": False,
            "run_in_order": True,
            "stop_on_first_failure": True,
            "method_comparison_allowed_after": "07_validate_scene_intake_bundle passes",
        },
        "access_summary": {
            "candidate_id": access_fields.get("Candidate ID", ""),
            "candidate_name": access_fields.get("Candidate name", ""),
            "decision": access_fields.get("Approve / conditional / reject", ""),
            "claim_wording": access_fields.get("Claim wording", ""),
        },
        "preflight": {
            "access_review_validation": access_validation,
            "storage_is_file": storage_path.exists() and storage_path.is_file(),
        },
        "paths": paths,
        "access_review": file_record(access_review),
        "storage": file_record(storage_path),
        "commands": commands,
        "provenance": build_provenance(
            script_path=__file__,
            inputs=[access_review, storage_path],
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"scene_id": args.scene_id, "workflow_status": status},
        ),
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(plan, f, indent=2)
    if output_md:
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(plan))

    print(f"Wrote post-approval workflow plan: {output_json}")
    if output_md:
        print(f"Wrote post-approval workflow Markdown: {output_md}")
    print(f"Workflow status: {status}")
    if status != "ready_to_execute":
        print(f"Blocked: {reason}", file=sys.stderr)
        return 1 if status != "invalid_arguments" else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
