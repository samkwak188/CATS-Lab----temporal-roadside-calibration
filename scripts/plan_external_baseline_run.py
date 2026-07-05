#!/usr/bin/env python3
"""Generate a reproducible run plan for an external calibration baseline."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys
from typing import Any

from provenance import build_provenance, file_record


CONFIG_PATH = Path("data/external_baselines/first_wave_baselines.json")
PLACEHOLDER_VALUES = {"", "unknown", "none", "template", "todo", "tbd"}
SCENE_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
REQUIRED_SCENE_FIELDS = [
    "scene_id",
    "access_status",
    "license_terms",
    "storage_path",
    "checksum",
    "privacy_status",
    "camera_type",
    "resolution",
    "fps",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate an external-baseline run plan.")
    parser.add_argument("--method", required=True, help="Baseline method ID.")
    parser.add_argument("--scene-card", required=True, help="Strict scene-card JSON path.")
    parser.add_argument("--frame-manifest", required=True, help="Frame extraction manifest JSON path.")
    parser.add_argument("--plan-json", required=True, help="Output run-plan JSON path.")
    parser.add_argument("--plan-md", default="", help="Optional output run-plan Markdown path.")
    parser.add_argument("--output-dir", default="", help="Planned method output directory.")
    parser.add_argument("--attempt-note", default="", help="Planned repo attempt note path.")
    parser.add_argument("--config", default=str(CONFIG_PATH), help="Baseline configuration JSON.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Plan date in YYYY-MM-DD format.")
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


def placeholder(value: Any) -> bool:
    return value is None or (
        isinstance(value, str) and value.strip().lower() in PLACEHOLDER_VALUES
    )


def load_baseline(config_path: Path, method: str) -> tuple[dict[str, Any], dict[str, Any]]:
    config = load_json_object(config_path)
    baselines = config.get("baselines")
    if not isinstance(baselines, dict):
        raise ValueError("baseline config must contain a baselines object")
    baseline = baselines.get(method)
    if not isinstance(baseline, dict):
        available = ", ".join(sorted(baselines))
        raise ValueError(f"unknown method {method}; available: {available}")
    return config, baseline


def validate_scene_card(path: Path) -> dict[str, Any]:
    card = load_json_object(path)
    errors: list[str] = []
    for field in REQUIRED_SCENE_FIELDS:
        if field not in card:
            errors.append(f"scene card missing field: {field}")
        elif placeholder(card[field]):
            errors.append(f"scene card field is not concrete: {field}")
    scene_id = card.get("scene_id")
    if not isinstance(scene_id, str) or not SCENE_ID_RE.match(scene_id):
        errors.append("scene_id must use letters, numbers, underscore, dash, or dot")
    storage_path = card.get("storage_path")
    if isinstance(storage_path, str) and not Path(storage_path).exists():
        errors.append(f"scene storage_path does not exist: {storage_path}")
    if errors:
        raise ValueError("; ".join(errors))
    return card


def validate_frame_manifest(path: Path) -> tuple[dict[str, Any], list[Path]]:
    manifest = load_json_object(path)
    frames = manifest.get("frames")
    frame_files = manifest.get("frame_files")
    saved_count = manifest.get("saved_frame_count")
    if not isinstance(frames, list) or not frames:
        raise ValueError("frame manifest must contain a non-empty frames list")
    if not isinstance(frame_files, list) or len(frame_files) != len(frames):
        raise ValueError("frame manifest frame_files must match frames length")
    if saved_count != len(frames):
        raise ValueError("saved_frame_count must match frames length")

    frame_paths: list[Path] = []
    for idx, (frame, file_info) in enumerate(zip(frames, frame_files)):
        if not isinstance(frame, dict) or not isinstance(frame.get("path"), str):
            raise ValueError(f"frame {idx} missing path")
        if not isinstance(file_info, dict):
            raise ValueError(f"frame file record {idx} is not an object")
        frame_path = Path(frame["path"])
        if not frame_path.exists():
            raise ValueError(f"frame path does not exist: {frame_path}")
        if file_info.get("exists") is not True:
            raise ValueError(f"frame file record {idx} does not confirm existence")
        if not isinstance(file_info.get("sha256"), str):
            raise ValueError(f"frame file record {idx} missing sha256")
        frame_paths.append(frame_path)
    return manifest, frame_paths


def format_item(value: str, replacements: dict[str, str]) -> str:
    return value.format(**replacements)


def format_list(values: list[Any], replacements: dict[str, str]) -> list[str]:
    output: list[str] = []
    for value in values:
        if not isinstance(value, str):
            raise ValueError("baseline config lists must contain strings")
        output.append(format_item(value, replacements))
    return output


def write_frame_list(frame_paths: list[Path], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    frame_list = output_dir / "frame_list.txt"
    frame_list.write_text("\n".join(str(path) for path in frame_paths) + "\n")
    return frame_list


def render_markdown(plan: dict[str, Any]) -> str:
    lines = [
        f"# {plan['method']['display_name']} External Baseline Run Plan",
        "",
        f"Date: {plan['date']}",
        f"Scene ID: {plan['scene']['scene_id']}",
        f"Claim level before execution: {plan['claim_control']['level_before_execution']}",
        "",
        "## Source",
        "",
        f"- Repo: {plan['method']['repo_url']}",
        f"- Paper: {plan['method']['paper_url']}",
        f"- Evidence IDs: {', '.join(plan['method']['evidence_ids'])}",
        f"- Source-inspection note: {plan['method']['source_attempt_note']}",
        "",
        "## Inputs",
        "",
        f"- Scene card: {plan['scene']['card_path']}",
        f"- Frame manifest: {plan['frames']['manifest_path']}",
        f"- Frame count: {plan['frames']['count']}",
        f"- Frame list: {plan['frames']['frame_list']}",
        "",
        "## Planned Outputs",
        "",
    ]
    lines.extend(f"- {path}" for path in plan["outputs"]["expected_outputs"])
    lines.extend(
        [
            "",
            "## Commands",
            "",
            "### Preflight",
            "",
            "```bash",
            *plan["commands"]["preflight"],
            "```",
            "",
            "### Setup",
            "",
            "```bash",
            *plan["commands"]["setup"],
            "```",
            "",
            "### Run",
            "",
            "```bash",
            *plan["commands"]["run"],
            "```",
            "",
            "### Record And Validate",
            "",
            "```bash",
            *plan["commands"]["record_and_validate"],
            "```",
            "",
            "## Claim Boundary",
            "",
            plan["claim_control"]["boundary"],
            "",
            "This plan is not reproduction evidence. It becomes an attempt only after the run command, run manifest, output artifact, and repo attempt note are all recorded and validated.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    config_path = Path(args.config)
    scene_card_path = Path(args.scene_card)
    frame_manifest_path = Path(args.frame_manifest)
    plan_json_path = Path(args.plan_json)

    try:
        config, baseline = load_baseline(config_path, args.method)
        scene_card = validate_scene_card(scene_card_path)
        frame_manifest, frame_paths = validate_frame_manifest(frame_manifest_path)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    scene_id = str(scene_card["scene_id"])
    date_compact = args.date.replace("-", "")
    output_dir = Path(args.output_dir) if args.output_dir else Path("outputs") / args.method / scene_id
    attempt_note = (
        Path(args.attempt_note)
        if args.attempt_note
        else Path("research/results") / f"{scene_id}_{args.method}_attempt_{date_compact}.md"
    )
    run_manifest = Path("research/run_manifests") / f"{scene_id}_{args.method}_external_attempt_manifest.json"
    frame_list = write_frame_list(frame_paths, output_dir)
    replacements = {
        "scene_id": scene_id,
        "frame_manifest": str(frame_manifest_path),
        "frame_list": str(frame_list),
        "output_dir": str(output_dir),
        "attempt_note": str(attempt_note),
        "run_manifest": str(run_manifest),
    }

    expected_outputs = format_list(baseline.get("expected_outputs", []), replacements)
    run_commands = format_list(baseline.get("run_commands", []), replacements)
    setup_commands = format_list(baseline.get("setup_commands", []), replacements)

    record_command = (
        "python3 scripts/record_run_manifest.py "
        f"--output {run_manifest} "
        f"--command \"<exact external baseline command>\" "
        "--exit-code <exit_code> "
        f"--inputs {scene_card_path} {frame_manifest_path} {frame_list} "
        f"--outputs {' '.join(expected_outputs)} "
        f"--notes \"{baseline['display_name']} external baseline attempt for {scene_id}\""
    )

    plan = {
        "date": args.date,
        "config_version": config.get("version"),
        "method": {
            "id": args.method,
            "display_name": baseline["display_name"],
            "repo_url": baseline["repo_url"],
            "paper_url": baseline["paper_url"],
            "evidence_ids": baseline["evidence_ids"],
            "source_attempt_note": baseline["source_attempt_note"],
        },
        "scene": {
            "scene_id": scene_id,
            "card_path": str(scene_card_path),
            "camera_type": scene_card.get("camera_type"),
            "resolution": scene_card.get("resolution"),
            "fps": scene_card.get("fps"),
            "privacy_status": scene_card.get("privacy_status"),
        },
        "frames": {
            "manifest_path": str(frame_manifest_path),
            "count": len(frame_paths),
            "source_video": frame_manifest.get("source_video"),
            "frame_list": str(frame_list),
            "files": [file_record(path) for path in frame_paths],
        },
        "outputs": {
            "output_dir": str(output_dir),
            "attempt_note": str(attempt_note),
            "run_manifest": str(run_manifest),
            "expected_outputs": expected_outputs,
        },
        "commands": {
            "preflight": [
                f"python3 scripts/validate_scene_card.py --card {scene_card_path} --require-storage --strict",
                f"python3 scripts/plan_external_baseline_run.py --method {args.method} --scene-card {scene_card_path} --frame-manifest {frame_manifest_path} --plan-json {plan_json_path}",
            ],
            "setup": setup_commands,
            "run": run_commands,
            "record_and_validate": [
                record_command,
                f"python3 scripts/validate_repo_attempt_note.py --note {attempt_note}",
                f"python3 scripts/validate_repo_attempt_note.py --note {attempt_note} --require-output",
            ],
        },
        "claim_control": {
            "level_before_execution": 0,
            "boundary": baseline["claim_boundary"],
            "forbidden_until_outputs_exist": [
                "installed",
                "run",
                "reproduced",
                "validated locally",
                "benchmark result",
            ],
        },
        "record_fields": baseline.get("record_fields", []),
        "provenance": build_provenance(
            __file__,
            inputs=[config_path, scene_card_path, frame_manifest_path],
            declared_outputs=[plan_json_path, frame_list, args.plan_md] if args.plan_md else [plan_json_path, frame_list],
            extra={"method": args.method, "scene_id": scene_id, "frame_count": len(frame_paths)},
        ),
    }

    plan_json_path.parent.mkdir(parents=True, exist_ok=True)
    with plan_json_path.open("w") as f:
        json.dump(plan, f, indent=2)
    if args.plan_md:
        plan_md_path = Path(args.plan_md)
        plan_md_path.parent.mkdir(parents=True, exist_ok=True)
        plan_md_path.write_text(render_markdown(plan))

    print(f"Wrote run plan: {plan_json_path}")
    if args.plan_md:
        print(f"Wrote run plan Markdown: {args.plan_md}")
    print(f"Wrote frame list: {frame_list}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
