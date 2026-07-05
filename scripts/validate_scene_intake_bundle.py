#!/usr/bin/env python3
"""Validate the full intake bundle before real-scene calibration work."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

from provenance import build_provenance, file_record


ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a real-scene intake bundle.")
    parser.add_argument("--scene-id", required=True, help="Expected scene identifier.")
    parser.add_argument("--access-review", required=True, help="Approved access-review note path.")
    parser.add_argument("--scene-card", required=True, help="Strict scene-card JSON path.")
    parser.add_argument("--frame-manifest", required=True, help="Frame extraction manifest JSON path.")
    parser.add_argument("--readiness-report", required=True, help="Scene readiness report JSON path.")
    parser.add_argument("--handoff-packet", default="", help="Optional scene handoff packet JSON path.")
    parser.add_argument("--require-handoff", action="store_true", help="Require a ready handoff packet.")
    parser.add_argument("--output-json", required=True, help="Output bundle validation JSON path.")
    parser.add_argument("--output-md", default="", help="Optional bundle validation Markdown path.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Validation date.")
    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_sha256(value: str) -> str:
    return value.split(":", 1)[1].lower() if value.lower().startswith("sha256:") else value.lower()


def load_json_object(path: Path) -> dict[str, Any]:
    with path.open("r") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def run_validator(label: str, command: list[str]) -> dict[str, Any]:
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    return {
        "label": label,
        "command": command,
        "returncode": result.returncode,
        "passed": result.returncode == 0,
        "stdout": result.stdout.splitlines(),
        "stderr": result.stderr.splitlines(),
    }


def make_check(label: str, status: str, errors: list[str] | None = None, warnings: list[str] | None = None) -> dict[str, Any]:
    return {
        "label": label,
        "status": status,
        "passed": status == "ready",
        "errors": errors or [],
        "warnings": warnings or [],
    }


def validate_access_review(path: str) -> dict[str, Any]:
    return run_validator(
        "approved access review",
        [
            sys.executable,
            "scripts/validate_access_review_note.py",
            "--note",
            path,
            "--require-approved",
        ],
    )


def validate_scene_card(path: str) -> dict[str, Any]:
    return run_validator(
        "strict scene card",
        [
            sys.executable,
            "scripts/validate_scene_card.py",
            "--card",
            path,
            "--require-storage",
            "--strict",
        ],
    )


def validate_frame_manifest(path_text: str) -> dict[str, Any]:
    path = Path(path_text)
    errors: list[str] = []
    warnings: list[str] = []
    try:
        manifest = load_json_object(path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return make_check("frame manifest", "blocked", [str(exc)])

    saved_count = manifest.get("saved_frame_count")
    if not isinstance(saved_count, int) or saved_count <= 0:
        errors.append("saved_frame_count must be a positive integer")
    if "provenance" not in manifest:
        errors.append("frame manifest must include provenance")

    frame_files = manifest.get("frame_files")
    if not isinstance(frame_files, list) or not frame_files:
        errors.append("frame_files must be a non-empty list")
        frame_files = []
    elif isinstance(saved_count, int) and len(frame_files) != saved_count:
        errors.append("frame_files count must match saved_frame_count")

    frames = manifest.get("frames")
    if not isinstance(frames, list) or not frames:
        errors.append("frames must be a non-empty list")
    elif isinstance(saved_count, int) and len(frames) != saved_count:
        errors.append("frames count must match saved_frame_count")

    source_video = manifest.get("source_video")
    if not isinstance(source_video, str) or not source_video:
        errors.append("source_video must be a concrete path")
    elif not Path(source_video).exists():
        errors.append(f"source_video does not exist: {source_video}")

    for idx, record in enumerate(frame_files):
        if not isinstance(record, dict):
            errors.append(f"frame_files[{idx}] must be an object")
            continue
        frame_path_text = record.get("path")
        sha_value = record.get("sha256")
        if not isinstance(frame_path_text, str) or not frame_path_text:
            errors.append(f"frame_files[{idx}] missing path")
            continue
        frame_path = Path(frame_path_text)
        if not frame_path.exists() or not frame_path.is_file():
            errors.append(f"frame file does not exist: {frame_path_text}")
            continue
        if not isinstance(sha_value, str) or not sha_value:
            errors.append(f"frame_files[{idx}] missing sha256")
            continue
        actual = sha256_file(frame_path)
        if actual != normalize_sha256(sha_value):
            errors.append(f"frame hash mismatch: {frame_path_text}")
        size = record.get("size_bytes")
        if isinstance(size, int) and size <= 0:
            warnings.append(f"frame_files[{idx}] has non-positive recorded size")

    return make_check("frame manifest", "blocked" if errors else "ready", errors, warnings)


def validate_readiness_report(path_text: str, scene_id: str) -> dict[str, Any]:
    path = Path(path_text)
    errors: list[str] = []
    warnings: list[str] = []
    try:
        report = load_json_object(path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return make_check("readiness report", "blocked", [str(exc)])

    if report.get("scene_id") != scene_id:
        errors.append("readiness report scene_id does not match expected scene_id")
    if "provenance" not in report:
        errors.append("readiness report must include provenance")
    if not isinstance(report.get("overall_status"), str) or not report.get("overall_status"):
        errors.append("readiness report must include overall_status")
    claim = report.get("claim_ceiling")
    if not isinstance(claim, dict):
        errors.append("readiness report must include claim_ceiling")
    else:
        level = claim.get("level")
        if not isinstance(level, int):
            errors.append("claim_ceiling.level must be an integer")
        wording = claim.get("wording")
        if not isinstance(wording, str) or not wording:
            errors.append("claim_ceiling.wording must be present")
    lanes = report.get("lanes")
    if not isinstance(lanes, dict) or not lanes:
        errors.append("readiness report must include non-empty lanes")
    elif any(not isinstance(lane, dict) for lane in lanes.values()):
        errors.append("readiness report lanes must be objects")

    return make_check("readiness report", "blocked" if errors else "ready", errors, warnings)


def validate_handoff_packet(path_text: str, scene_id: str, required: bool) -> dict[str, Any]:
    if not path_text:
        status = "blocked" if required else "skipped"
        errors = ["handoff packet is required"] if required else []
        return {
            "label": "handoff packet",
            "status": status,
            "passed": not required,
            "errors": errors,
            "warnings": [],
        }

    path = Path(path_text)
    errors: list[str] = []
    warnings: list[str] = []
    try:
        packet = load_json_object(path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return make_check("handoff packet", "blocked", [str(exc)])

    if packet.get("scene_id") != scene_id:
        errors.append("handoff packet scene_id does not match expected scene_id")
    if packet.get("packet_status") != "ready_for_review":
        errors.append("handoff packet must have packet_status=ready_for_review")
    if "provenance" not in packet:
        errors.append("handoff packet must include provenance")
    return make_check("handoff packet", "blocked" if errors else "ready", errors, warnings)


def output_status(checks: list[dict[str, Any]]) -> str:
    if all(check.get("passed") for check in checks):
        if any(check.get("label") == "handoff packet" and check.get("status") == "ready" for check in checks):
            return "ready_for_mentor_review"
        return "ready_for_scene_work"
    return "blocked"


def collect_errors(checks: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    for check in checks:
        for error in check.get("errors", []):
            errors.append(f"{check['label']}: {error}")
        if "passed" in check and not check["passed"] and check.get("returncode") is not None:
            stderr = "; ".join(check.get("stderr", []))
            errors.append(f"{check['label']}: validator returned {check['returncode']}: {stderr}")
    return errors


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Scene Intake Bundle Validation: {report['scene_id']}",
        "",
        f"Date: {report['date']}",
        f"Bundle status: {report['bundle_status']}",
        "",
        "## Checks",
        "",
        "| Check | Passed | Status / Return Code |",
        "|---|---:|---|",
    ]
    for check in report["checks"]:
        status = check.get("status", check.get("returncode"))
        lines.append(f"| {check['label']} | {str(check.get('passed')).lower()} | {status} |")
    lines.extend(["", "## Errors", ""])
    if report["errors"]:
        lines.extend(f"- {error}" for error in report["errors"])
    else:
        lines.append("- None.")
    lines.extend(["", "## Artifact Paths", ""])
    for label, record in report["artifacts"].items():
        lines.append(f"- {label}: {record['path']}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None

    checks = [
        validate_access_review(args.access_review),
        validate_scene_card(args.scene_card),
        validate_frame_manifest(args.frame_manifest),
        validate_readiness_report(args.readiness_report, args.scene_id),
        validate_handoff_packet(args.handoff_packet, args.scene_id, args.require_handoff),
    ]
    status = output_status(checks)
    errors = collect_errors(checks)
    inputs = [
        args.access_review,
        args.scene_card,
        args.frame_manifest,
        args.readiness_report,
    ]
    if args.handoff_packet:
        inputs.append(args.handoff_packet)

    report = {
        "date": args.date,
        "scene_id": args.scene_id,
        "bundle_status": status,
        "errors": errors,
        "checks": checks,
        "artifacts": {
            "access_review": file_record(args.access_review),
            "scene_card": file_record(args.scene_card),
            "frame_manifest": file_record(args.frame_manifest),
            "readiness_report": file_record(args.readiness_report),
            "handoff_packet": file_record(args.handoff_packet) if args.handoff_packet else {"path": "", "exists": False},
        },
        "provenance": build_provenance(
            script_path=__file__,
            inputs=inputs,
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"bundle_status": status},
        ),
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(report, f, indent=2)
    if output_md:
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(report))

    print(f"Wrote scene intake bundle report: {output_json}")
    if output_md:
        print(f"Wrote scene intake bundle Markdown: {output_md}")
    return 0 if status != "blocked" else 1


if __name__ == "__main__":
    raise SystemExit(main())
