#!/usr/bin/env python3
"""Build a scene-card draft from an approved access review."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

from provenance import build_provenance, file_record


ROOT = Path(__file__).resolve().parents[1]
FIELD_RE = re.compile(r"^([A-Za-z0-9 /._-]+):\s*(.*)$")
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a scene-card JSON draft from an approved access review.")
    parser.add_argument("--access-review", required=True, help="Approved access-review note path.")
    parser.add_argument("--scene-id", required=True, help="Scene ID for the generated scene card.")
    parser.add_argument("--output-card", required=True, help="Output scene-card JSON path.")
    parser.add_argument("--output-plan-json", default="", help="Optional registration-plan JSON path.")
    parser.add_argument("--output-plan-md", default="", help="Optional registration-plan Markdown path.")
    parser.add_argument("--storage-path", default="", help="Approved local video/dataset path if already available.")
    parser.add_argument("--checksum", default="", help="Optional checksum for storage_path; computed automatically for files.")
    parser.add_argument("--receipt-date", default=date.today().isoformat(), help="Receipt or draft date.")
    parser.add_argument("--resolution", default="not_available", help="Scene video resolution.")
    parser.add_argument("--fps", default="not_available", help="Scene FPS.")
    parser.add_argument("--duration", default="not_available", help="Scene duration.")
    parser.add_argument("--camera-type", default="fixed roadside camera", help="Camera type.")
    parser.add_argument("--fixed-ptz", default="fixed", help="fixed/ptz/unknown camera status.")
    parser.add_argument("--lens-type", default="not_available", help="Lens type.")
    parser.add_argument("--weather-lighting", default="not_available", help="Weather/lighting description.")
    parser.add_argument("--road-type", default="not_available", help="Road type.")
    parser.add_argument("--known-distances", default="not_available", help="Known distance/scale evidence.")
    parser.add_argument("--calibration-files", default="not_available", help="Calibration files status/path.")
    parser.add_argument("--map-satellite-available", default="not_available", help="Map/satellite availability.")
    parser.add_argument("--lidar-radar-gps-available", default="not_available", help="LiDAR/radar/GPS availability.")
    parser.add_argument("--ground-truth-speed", default="not_available", help="Ground-truth speed status.")
    parser.add_argument("--ground-truth-tracks", default="not_available", help="Ground-truth track status.")
    parser.add_argument("--known-av-labels", default="not_available", help="Known AV-label status.")
    parser.add_argument("--redistribution-allowed", action="store_true", help="Set redistribution_allowed=true.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Plan date.")
    return parser.parse_args()


def parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            fields[match.group(1).strip()] = match.group(2).strip()
    return fields


def split_sections(text: str) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    headings = list(HEADING_RE.finditer(text))
    top_text = text[: headings[0].start()] if headings else text
    sections: dict[str, dict[str, str]] = {}
    for idx, heading in enumerate(headings):
        name = heading.group(1).strip()
        start = heading.end()
        end = headings[idx + 1].start() if idx + 1 < len(headings) else len(text)
        sections[name] = parse_fields(text[start:end])
    return parse_fields(top_text), sections


def field(top: dict[str, str], sections: dict[str, dict[str, str]], key: str, default: str = "") -> str:
    if "." not in key:
        return top.get(key, default)
    section, name = key.split(".", 1)
    return sections.get(section, {}).get(name, default)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_access_validator(path: str) -> dict[str, Any]:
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
        "command": [
            sys.executable,
            "scripts/validate_access_review_note.py",
            "--note",
            path,
            "--require-approved",
        ],
        "returncode": result.returncode,
        "passed": result.returncode == 0,
        "stdout": result.stdout.splitlines(),
        "stderr": result.stderr.splitlines(),
    }


def storage_and_checksum(args: argparse.Namespace) -> tuple[str, str, list[str], str]:
    warnings: list[str] = []
    if not args.storage_path:
        return "unknown", "unknown", ["storage path not provided; generated card is a draft"], "draft_pending_storage"

    storage_path = Path(args.storage_path)
    if not storage_path.exists():
        warnings.append(f"storage path does not exist yet: {args.storage_path}")
        checksum = args.checksum or "unknown"
        return args.storage_path, checksum, warnings, "draft_pending_existing_storage"
    if storage_path.is_file():
        checksum = args.checksum or f"sha256:{sha256_file(storage_path)}"
        return args.storage_path, checksum, warnings, "strict_ready_candidate"
    checksum = args.checksum or "unknown"
    if checksum == "unknown":
        warnings.append("storage path is a directory; provide --checksum before strict validation")
        return args.storage_path, checksum, warnings, "draft_pending_directory_checksum"
    return args.storage_path, checksum, warnings, "strict_ready_candidate"


def allowed_outputs(top: dict[str, str], sections: dict[str, dict[str, str]]) -> str:
    derived = field(top, sections, "License and Access.Derived output status", "not_available")
    screenshots = field(top, sections, "License and Access.Screenshot sharing status", "not_available")
    display = field(top, sections, "Ingestion Readiness.Public display allowed now", "not_available")
    return f"derived_outputs={derived}; screenshots={screenshots}; public_display={display}"


def build_card(args: argparse.Namespace, top: dict[str, str], sections: dict[str, dict[str, str]]) -> tuple[dict[str, Any], dict[str, Any]]:
    storage_path, checksum, warnings, status = storage_and_checksum(args)
    candidate_name = field(top, sections, "Candidate name", "approved_source")
    access_url = field(top, sections, "Access URL", "not_available")
    source_url = field(top, sections, "Primary source URL", "not_available")
    doi = field(top, sections, "Dataset DOI", "not_available")
    license_label = field(top, sections, "License and Access.License label", "not_available")
    license_scope = field(top, sections, "License and Access.License applies to", "not_available")
    citation = field(top, sections, "License and Access.Required citation", "not_available")
    privacy = field(top, sections, "Privacy and Storage.Privacy review status", "not_available")
    risk = field(top, sections, "Privacy and Storage.Personal data risk", "not_available")
    retention = field(top, sections, "Privacy and Storage.Retention or deletion plan", "not_available")

    card = {
        "scene_id": args.scene_id,
        "owner_source": f"{candidate_name}; {source_url}; access={access_url}",
        "access_status": "approved_access_review",
        "license_terms": f"{license_label}; scope={license_scope}; citation={citation}",
        "receipt_date": args.receipt_date,
        "storage_path": storage_path,
        "checksum": checksum,
        "privacy_status": f"{privacy}; personal_data_risk={risk}",
        "redistribution_allowed": bool(args.redistribution_allowed),
        "camera_type": args.camera_type,
        "resolution": args.resolution,
        "fps": args.fps,
        "duration": args.duration,
        "fixed_ptz_unknown": args.fixed_ptz,
        "lens_type": args.lens_type,
        "weather_lighting": args.weather_lighting,
        "road_type": args.road_type,
        "known_distances": args.known_distances,
        "calibration_files": args.calibration_files,
        "map_satellite_available": args.map_satellite_available,
        "lidar_radar_gps_available": args.lidar_radar_gps_available,
        "ground_truth_speed": args.ground_truth_speed,
        "ground_truth_tracks": args.ground_truth_tracks,
        "known_av_labels": args.known_av_labels,
        "allowed_outputs": allowed_outputs(top, sections),
        "notes": (
            f"Generated from access review {args.access_review}. "
            f"Dataset DOI: {doi}. Retention/deletion: {retention}. "
            "Validate with scripts/validate_scene_card.py before interpretation."
        ),
    }
    plan = {
        "date": args.date,
        "scene_id": args.scene_id,
        "registration_status": status,
        "warnings": warnings,
        "strict_validation_command": [
            "python3",
            "scripts/validate_scene_card.py",
            "--card",
            args.output_card,
            "--require-storage",
            "--strict",
        ],
        "next_actions": next_actions(status),
    }
    return card, plan


def next_actions(status: str) -> list[str]:
    if status == "strict_ready_candidate":
        return [
            "Run strict scene-card validation.",
            "Extract frames with scripts/extract_frames.py.",
            "Build scene readiness report.",
            "Build handoff packet and validate the scene-intake bundle.",
        ]
    return [
        "Record approved storage path and checksum before strict validation.",
        "Do not extract frames or run calibration until strict scene-card validation passes.",
    ]


def render_plan(plan: dict[str, Any], card_path: str) -> str:
    lines = [
        f"# Scene Card Registration Plan: {plan['scene_id']}",
        "",
        f"Date: {plan['date']}",
        f"Registration status: {plan['registration_status']}",
        f"Scene card: {card_path}",
        "",
        "## Warnings",
        "",
    ]
    if plan["warnings"]:
        lines.extend(f"- {warning}" for warning in plan["warnings"])
    else:
        lines.append("- None.")
    lines.extend(["", "## Strict Validation Command", "", "```bash", " ".join(plan["strict_validation_command"]), "```", "", "## Next Actions", ""])
    lines.extend(f"- {item}" for item in plan["next_actions"])
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    access_review_path = Path(args.access_review)
    try:
        review_text = access_review_path.read_text()
    except OSError as exc:
        print(f"ERROR: could not read access review: {exc}", file=sys.stderr)
        return 2

    access_validation = run_access_validator(args.access_review)
    if not access_validation["passed"]:
        for line in access_validation["stderr"]:
            print(f"ERROR: access review is not approved: {line}", file=sys.stderr)
        return 1

    top, sections = split_sections(review_text)
    card, plan = build_card(args, top, sections)
    output_card = Path(args.output_card)
    output_plan_json = Path(args.output_plan_json) if args.output_plan_json else None
    output_plan_md = Path(args.output_plan_md) if args.output_plan_md else None

    plan["access_review_validation"] = access_validation
    plan["scene_card_file"] = file_record(output_card)
    plan["provenance"] = build_provenance(
        script_path=__file__,
        inputs=[access_review_path] + ([args.storage_path] if args.storage_path else []),
        declared_outputs=[output_card]
        + ([output_plan_json] if output_plan_json else [])
        + ([output_plan_md] if output_plan_md else []),
        extra={"scene_id": args.scene_id, "registration_status": plan["registration_status"]},
    )

    output_card.parent.mkdir(parents=True, exist_ok=True)
    with output_card.open("w") as f:
        json.dump(card, f, indent=2)
    plan["scene_card_file"] = file_record(output_card)
    if output_plan_json:
        output_plan_json.parent.mkdir(parents=True, exist_ok=True)
        with output_plan_json.open("w") as f:
            json.dump(plan, f, indent=2)
    if output_plan_md:
        output_plan_md.parent.mkdir(parents=True, exist_ok=True)
        output_plan_md.write_text(render_plan(plan, args.output_card))

    print(f"Wrote scene card: {output_card}")
    if output_plan_json:
        print(f"Wrote registration plan JSON: {output_plan_json}")
    if output_plan_md:
        print(f"Wrote registration plan Markdown: {output_plan_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
