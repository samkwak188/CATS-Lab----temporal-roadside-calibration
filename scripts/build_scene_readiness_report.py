#!/usr/bin/env python3
"""Build a scene-readiness report for roadside calibration experiments."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

from provenance import build_provenance, file_record


SCENE_REQUIRED_FIELDS = [
    "scene_id",
    "owner_source",
    "access_status",
    "license_terms",
    "receipt_date",
    "storage_path",
    "checksum",
    "privacy_status",
    "redistribution_allowed",
    "camera_type",
    "resolution",
    "fps",
    "duration",
    "fixed_ptz_unknown",
    "lens_type",
    "weather_lighting",
    "road_type",
    "known_distances",
    "calibration_files",
    "map_satellite_available",
    "lidar_radar_gps_available",
    "ground_truth_speed",
    "ground_truth_tracks",
    "known_av_labels",
    "allowed_outputs",
    "notes",
]
PLACEHOLDERS = {"", "unknown", "none", "template", "todo", "tbd"}
EXPLICIT_UNAVAILABLE = {
    "not_available",
    "not applicable",
    "not_applicable",
    "not_provided",
    "not provided",
}
SCENE_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
SHA256_RE = re.compile(r"^(?:sha256:)?[0-9a-fA-F]{64}$")
FIRST_WAVE_METHODS = ["geocalib", "anycalib", "deep_vp"]

Point = tuple[float, float]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a scene-readiness JSON/Markdown report.")
    parser.add_argument("--scene-card", required=True, help="Scene-card JSON path.")
    parser.add_argument("--frame-manifest", default="", help="Frame extraction manifest JSON path.")
    parser.add_argument("--homography-points", default="", help="Optional homography point annotation JSON.")
    parser.add_argument("--homography-results", nargs="*", default=[], help="Optional homography result JSON files.")
    parser.add_argument("--stability-result", default="", help="Optional homography stability JSON result.")
    parser.add_argument("--tracks", default="", help="Optional image-space track JSON.")
    parser.add_argument("--trajectory-sensitivity", default="", help="Optional trajectory sensitivity JSON result.")
    parser.add_argument("--output-json", required=True, help="Output readiness report JSON.")
    parser.add_argument("--output-md", default="", help="Optional Markdown report path.")
    parser.add_argument(
        "--external-methods",
        nargs="*",
        default=FIRST_WAVE_METHODS,
        help="External baseline method IDs to include in next-action commands.",
    )
    parser.add_argument("--date", default=date.today().isoformat(), help="Report date.")
    return parser.parse_args()


def load_json(path: Path) -> Any:
    try:
        with path.open("r") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read {path}: {exc}") from exc


def load_json_object(path: Path) -> dict[str, Any]:
    data = load_json(path)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_sha256(value: str) -> str:
    return value.split(":", 1)[1].lower() if value.lower().startswith("sha256:") else value.lower()


def hard_placeholder(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip().lower() in PLACEHOLDERS
    return value == []


def explicit_unavailable(value: Any) -> bool:
    return isinstance(value, str) and value.strip().lower() in EXPLICIT_UNAVAILABLE


def concrete_support(value: Any) -> bool:
    return not hard_placeholder(value) and not explicit_unavailable(value)


def finite_float(value: Any, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite")
    return number


def parse_point(value: Any, label: str) -> Point:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{label} must be a 2-element list")
    return (finite_float(value[0], f"{label}[0]"), finite_float(value[1], f"{label}[1]"))


def cross(origin: Point, a: Point, b: Point) -> float:
    return (a[0] - origin[0]) * (b[1] - origin[1]) - (a[1] - origin[1]) * (b[0] - origin[0])


def convex_hull(points: list[Point]) -> list[Point]:
    unique = sorted(set(points))
    if len(unique) <= 1:
        return unique
    lower: list[Point] = []
    for point in unique:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper: list[Point] = []
    for point in reversed(unique):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def polygon_area(points: list[Point]) -> float:
    if len(points) < 3:
        return 0.0
    total = 0.0
    for idx, point in enumerate(points):
        nxt = points[(idx + 1) % len(points)]
        total += point[0] * nxt[1] - nxt[0] * point[1]
    return abs(total) / 2.0


def make_lane(
    status: str,
    summary: str,
    evidence: list[str] | None = None,
    errors: list[str] | None = None,
    warnings: list[str] | None = None,
    next_actions: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "status": status,
        "summary": summary,
        "evidence": evidence or [],
        "errors": errors or [],
        "warnings": warnings or [],
        "next_actions": next_actions or [],
    }


def validate_scene_card(path: Path) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    evidence = [str(path)]
    try:
        card = load_json_object(path)
    except ValueError as exc:
        return None, make_lane("blocked", "Scene card could not be read.", evidence, [str(exc)])

    for field in SCENE_REQUIRED_FIELDS:
        if field not in card:
            errors.append(f"missing required field: {field}")
        elif hard_placeholder(card[field]):
            errors.append(f"field is not concrete: {field}")

    scene_id = card.get("scene_id")
    if not isinstance(scene_id, str) or not SCENE_ID_RE.match(scene_id):
        errors.append("scene_id must use letters, numbers, underscore, dash, or dot")

    storage_path = card.get("storage_path")
    storage_file = False
    if isinstance(storage_path, str) and not hard_placeholder(storage_path):
        storage = Path(storage_path)
        if not storage.exists():
            errors.append(f"storage_path does not exist: {storage_path}")
        storage_file = storage.is_file()
    else:
        errors.append("storage_path must be a concrete path")

    checksum = card.get("checksum")
    if not isinstance(checksum, str) or not SHA256_RE.match(checksum):
        errors.append("checksum must be sha256:<64 hex chars> or a 64-char hex digest")
    elif isinstance(storage_path, str) and Path(storage_path).exists() and storage_file:
        if sha256_file(Path(storage_path)) != normalize_sha256(checksum):
            errors.append("checksum does not match storage_path file")
    elif isinstance(storage_path, str) and Path(storage_path).exists():
        warnings.append("checksum was not compared because storage_path is a directory")

    if not isinstance(card.get("redistribution_allowed"), bool):
        errors.append("redistribution_allowed must be boolean")

    if errors:
        return card, make_lane(
            "blocked",
            "Scene registration is incomplete or invalid.",
            evidence,
            errors,
            warnings,
            ["Fix the scene card, then run scripts/validate_scene_card.py with --require-storage --strict."],
        )

    return card, make_lane(
        "ready",
        "Scene card is strict-ready for reproducible ingestion.",
        evidence,
        warnings=warnings,
        next_actions=["Use this scene card as a hashed input in run manifests."],
    )


def validate_frame_manifest(path_text: str) -> tuple[dict[str, Any] | None, list[Path], dict[str, Any]]:
    if not path_text:
        return None, [], make_lane(
            "blocked",
            "No frame manifest was provided.",
            next_actions=["Extract frames with scripts/extract_frames.py and provide data/frames/<scene>/manifest.json."],
        )
    path = Path(path_text)
    evidence = [str(path)]
    errors: list[str] = []
    warnings: list[str] = []
    try:
        manifest = load_json_object(path)
    except ValueError as exc:
        return None, [], make_lane("blocked", "Frame manifest could not be read.", evidence, [str(exc)])

    frames = manifest.get("frames")
    frame_files = manifest.get("frame_files")
    if not isinstance(frames, list) or not frames:
        errors.append("frames must be a non-empty list")
        frames = []
    if not isinstance(frame_files, list) or len(frame_files) != len(frames):
        errors.append("frame_files must be a list with the same length as frames")
        frame_files = []
    if manifest.get("saved_frame_count") != len(frames):
        errors.append("saved_frame_count must match frames length")
    if "provenance" not in manifest:
        warnings.append("frame manifest does not include provenance")

    frame_paths: list[Path] = []
    for idx, frame in enumerate(frames):
        if not isinstance(frame, dict) or not isinstance(frame.get("path"), str):
            errors.append(f"frame {idx} is missing a path")
            continue
        frame_path = Path(frame["path"])
        frame_paths.append(frame_path)
        if not frame_path.exists():
            errors.append(f"frame path does not exist: {frame_path}")
            continue
        if idx < len(frame_files):
            file_info = frame_files[idx]
            if not isinstance(file_info, dict):
                errors.append(f"frame_files[{idx}] is not an object")
            elif file_info.get("sha256") != sha256_file(frame_path):
                errors.append(f"frame hash mismatch: {frame_path}")

    if errors:
        return manifest, frame_paths, make_lane(
            "blocked",
            "Frame manifest is not ready for calibration.",
            evidence,
            errors,
            warnings,
            ["Regenerate frames with scripts/extract_frames.py and keep manifest.json with frame hashes."],
        )

    return manifest, frame_paths, make_lane(
        "ready",
        f"Frame manifest is ready with {len(frame_paths)} frame(s).",
        evidence,
        warnings=warnings,
        next_actions=["Use the same frame manifest for manual geometry and external baselines."],
    )


def validate_homography_points(path_text: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    if not path_text:
        return None, make_lane(
            "blocked",
            "No homography point annotations were provided.",
            next_actions=["Annotate 4+ non-collinear road-plane correspondences."],
        )
    path = Path(path_text)
    evidence = [str(path)]
    errors: list[str] = []
    try:
        data = load_json_object(path)
        image_points = [parse_point(item, f"image_points[{idx}]") for idx, item in enumerate(data.get("image_points", []))]
        world_points = [parse_point(item, f"world_points[{idx}]") for idx, item in enumerate(data.get("world_points", []))]
    except ValueError as exc:
        return None, make_lane("blocked", "Homography annotations could not be read.", evidence, [str(exc)])

    if len(image_points) != len(world_points):
        errors.append("image_points and world_points must have the same length")
    if len(image_points) < 4:
        errors.append("at least 4 point pairs are required")
    for name, points in (("image_points", image_points), ("world_points", world_points)):
        if len(points) != len(set(points)):
            errors.append(f"{name} contains duplicate points")
        area = polygon_area(convex_hull(points))
        if area <= 1e-6:
            errors.append(f"{name} appears degenerate; convex hull area={area:.6g}")
    input_image = data.get("input_image")
    if not isinstance(input_image, str) or not input_image:
        errors.append("input_image is required for real-scene readiness")
    elif not Path(input_image).exists():
        errors.append(f"input_image does not exist: {input_image}")

    if errors:
        return data, make_lane(
            "blocked",
            "Homography annotations are not ready.",
            evidence,
            errors,
            next_actions=["Fix annotations and run scripts/validate_homography_points.py --require-image."],
        )

    return data, make_lane(
        "ready",
        f"Homography annotations are ready with {len(image_points)} point pair(s).",
        evidence,
        next_actions=["Compute homography with scripts/compute_homography.py."],
    )


def validate_json_result(path_text: str, name: str, required_keys: list[str]) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    if not path_text:
        return None, make_lane(
            "blocked",
            f"No {name} result was provided.",
            next_actions=[f"Generate a {name} result before claiming this lane."],
        )
    path = Path(path_text)
    evidence = [str(path)]
    errors: list[str] = []
    try:
        data = load_json_object(path)
    except ValueError as exc:
        return None, make_lane("blocked", f"{name} result could not be read.", evidence, [str(exc)])
    for key in required_keys:
        if key not in data:
            errors.append(f"missing key: {key}")
    if "provenance" not in data:
        errors.append("missing provenance")
    if errors:
        return data, make_lane(
            "blocked",
            f"{name} result is incomplete.",
            evidence,
            errors,
            next_actions=[f"Regenerate or inspect {name} output before using it as evidence."],
        )
    return data, make_lane("ready", f"{name} result is present with provenance.", evidence)


def validate_homography_results(paths: list[str]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if not paths:
        return [], make_lane(
            "blocked",
            "No homography result JSON was provided.",
            next_actions=["Run scripts/compute_homography.py after annotations validate."],
        )
    results: list[dict[str, Any]] = []
    errors: list[str] = []
    evidence: list[str] = []
    for path_text in paths:
        path = Path(path_text)
        evidence.append(str(path))
        try:
            data = load_json_object(path)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        for key in ["homography_img_to_world", "mean_reprojection_error_world_units", "provenance"]:
            if key not in data:
                errors.append(f"{path}: missing key {key}")
        results.append(data)
    if errors:
        return results, make_lane(
            "blocked",
            "One or more homography results are incomplete.",
            evidence,
            errors,
            next_actions=["Regenerate homography outputs with scripts/compute_homography.py."],
        )
    return results, make_lane(
        "ready",
        f"{len(results)} homography result(s) are available.",
        evidence,
        next_actions=["Use two or more comparable homographies for temporal stability scoring."],
    )


def validate_tracks(path_text: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    if not path_text:
        return None, make_lane(
            "blocked",
            "No track file was provided.",
            next_actions=["Add image-space vehicle tracks before downstream sensitivity analysis."],
        )
    path = Path(path_text)
    evidence = [str(path)]
    errors: list[str] = []
    try:
        data = load_json_object(path)
    except ValueError as exc:
        return None, make_lane("blocked", "Track file could not be read.", evidence, [str(exc)])
    tracks = data.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        errors.append("tracks must be a non-empty list")
        tracks = []
    track_ids: set[str] = set()
    for track_idx, track in enumerate(tracks):
        if not isinstance(track, dict):
            errors.append(f"tracks[{track_idx}] must be an object")
            continue
        track_id = track.get("track_id")
        if not isinstance(track_id, str) or not track_id:
            errors.append(f"tracks[{track_idx}].track_id must be a non-empty string")
            continue
        track_ids.add(track_id)
        samples = track.get("samples")
        if not isinstance(samples, list) or len(samples) < 2:
            errors.append(f"{track_id}: samples must contain at least two points")
            continue
        previous_time: float | None = None
        for sample_idx, sample in enumerate(samples):
            if not isinstance(sample, dict):
                errors.append(f"{track_id}.samples[{sample_idx}] must be an object")
                continue
            try:
                time_sec = finite_float(sample.get("time_sec"), f"{track_id}.samples[{sample_idx}].time_sec")
                parse_point(sample.get("image_point"), f"{track_id}.samples[{sample_idx}].image_point")
            except ValueError as exc:
                errors.append(str(exc))
                continue
            if previous_time is not None and time_sec <= previous_time:
                errors.append(f"{track_id}: sample times must be strictly increasing")
            previous_time = time_sec
    pairwise_ttc = data.get("pairwise_ttc", [])
    if pairwise_ttc is not None and not isinstance(pairwise_ttc, list):
        errors.append("pairwise_ttc must be a list")
    elif isinstance(pairwise_ttc, list):
        for pair_idx, pair in enumerate(pairwise_ttc):
            if not isinstance(pair, dict):
                errors.append(f"pairwise_ttc[{pair_idx}] must be an object")
                continue
            if pair.get("follower_track_id") not in track_ids or pair.get("leader_track_id") not in track_ids:
                errors.append(f"pairwise_ttc[{pair_idx}] references unknown track IDs")

    if errors:
        return data, make_lane(
            "blocked",
            "Track file is not ready.",
            evidence,
            errors,
            next_actions=["Fix track samples before running scripts/analyze_trajectory_sensitivity.py."],
        )
    return data, make_lane(
        "ready",
        f"Track file is ready with {len(track_ids)} track(s).",
        evidence,
        next_actions=["Run scripts/analyze_trajectory_sensitivity.py after homography outputs exist."],
    )


def scene_has_metric_scale(card: dict[str, Any] | None) -> bool:
    if not card:
        return False
    for field in ["known_distances", "calibration_files", "map_satellite_available", "ground_truth_speed"]:
        if concrete_support(card.get(field)):
            return True
    return False


def command_list(scene_id: str, args: argparse.Namespace) -> dict[str, list[str]]:
    frame_manifest = args.frame_manifest or f"data/frames/{scene_id}/manifest.json"
    commands = {
        "scene_ingestion": [
            f"python3 scripts/validate_scene_card.py --card {args.scene_card} --require-storage --strict",
            f"python3 scripts/extract_frames.py --video data/raw_videos/{scene_id}.mp4 --out-dir data/frames/{scene_id} --every-n-frames 60 --max-frames 20",
        ],
        "manual_homography": [
            f"python3 scripts/validate_homography_points.py --points data/annotations/{scene_id}.json --require-image",
            f"python3 scripts/compute_homography.py --points data/annotations/{scene_id}.json --output outputs/homography/{scene_id}_reference.json",
        ],
        "temporal_stability": [
            f"python3 scripts/score_homography_stability.py --results outputs/homography/{scene_id}_frame_000.json outputs/homography/{scene_id}_frame_300.json --output outputs/homography/{scene_id}_stability.json",
        ],
        "trajectory_sensitivity": [
            f"python3 scripts/analyze_trajectory_sensitivity.py --tracks data/annotations/{scene_id}_tracks.json --homographies outputs/homography/{scene_id}_reference.json outputs/homography/{scene_id}_candidate.json --output outputs/trajectory_sensitivity/{scene_id}_sensitivity.json",
        ],
        "external_baselines": [],
    }
    for method in args.external_methods:
        commands["external_baselines"].append(
            "python3 scripts/plan_external_baseline_run.py "
            f"--method {method} --scene-card {args.scene_card} --frame-manifest {frame_manifest} "
            f"--plan-json research/results/{scene_id}_{method}_run_plan.json "
            f"--plan-md research/results/{scene_id}_{method}_run_plan.md"
        )
    return commands


def claim_level(
    scene_ready: bool,
    frame_ready: bool,
    homography_ready: bool,
    stability_ready: bool,
    trajectory_ready: bool,
    metric_scale: bool,
) -> tuple[int, str, list[str]]:
    missing: list[str] = []
    if not scene_ready or not frame_ready:
        missing.append("strict scene card and frame manifest")
        return 1, "Local tooling and synthetic fixtures may be ready, but real scene ingestion is not proven.", missing
    level = 2
    wording = "A real or approved scene is registered and frame ingestion is reproducible."
    if not homography_ready:
        missing.append("homography result JSON with provenance")
        return level, wording, missing
    level = 3
    wording = "Single-frame road-plane geometry evidence exists for the scene."
    if not stability_ready:
        missing.append("temporal stability result from two or more comparable homographies")
        return level, wording, missing
    level = 4
    wording = "Temporal geometry stability evidence exists for the scene."
    if not trajectory_ready:
        missing.append("trajectory sensitivity result")
        return level, wording, missing
    if not metric_scale:
        missing.append("metric scale source such as measured distances, map alignment, calibration file, or speed ground truth")
        return level, wording + " Downstream sensitivity exists but is not metric traffic analytics.", missing
    level = 6
    wording = "Metric downstream traffic-feature evidence may be considered if tracks and sensitivity outputs validate."
    return level, wording, missing


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Scene Readiness Report: {report['scene_id']}",
        "",
        f"Date: {report['date']}",
        f"Overall status: {report['overall_status']}",
        f"Maximum current claim level: {report['claim_ceiling']['level']}",
        f"Claim wording: {report['claim_ceiling']['wording']}",
        "",
        "## Lanes",
        "",
        "| Lane | Status | Summary |",
        "|---|---|---|",
    ]
    for lane_name, lane in report["lanes"].items():
        lines.append(f"| {lane_name} | {lane['status']} | {lane['summary']} |")
    lines.extend(["", "## Missing For Next Claim", ""])
    if report["claim_ceiling"]["missing_for_next_level"]:
        lines.extend(f"- {item}" for item in report["claim_ceiling"]["missing_for_next_level"])
    else:
        lines.append("- No missing item identified by this readiness report.")
    lines.extend(["", "## Next Commands", ""])
    for group, commands in report["recommended_commands"].items():
        lines.extend([f"### {group}", "", "```bash", *commands, "```", ""])
    lines.append("This report is an intake artifact. It does not replace output-specific validation, visual review, run manifests, or claim review.")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()

    unknown_methods = sorted(set(args.external_methods) - set(FIRST_WAVE_METHODS))
    if unknown_methods:
        print(f"ERROR: unknown external methods: {', '.join(unknown_methods)}", file=sys.stderr)
        return 2

    scene_path = Path(args.scene_card)
    scene_card, scene_lane = validate_scene_card(scene_path)
    scene_id = str(scene_card.get("scene_id")) if scene_card and isinstance(scene_card.get("scene_id"), str) else "unknown_scene"
    frame_manifest, frame_paths, frame_lane = validate_frame_manifest(args.frame_manifest)
    homography_points, points_lane = validate_homography_points(args.homography_points)
    homography_results, homography_lane = validate_homography_results(args.homography_results)
    stability_result, stability_lane = validate_json_result(
        args.stability_result,
        "stability",
        ["per_result_vs_reference", "provenance"],
    )
    tracks, tracks_lane = validate_tracks(args.tracks)
    trajectory_result, trajectory_lane = validate_json_result(
        args.trajectory_sensitivity,
        "trajectory sensitivity",
        ["sensitivity_vs_reference", "provenance"],
    )

    scene_ready = scene_lane["status"] == "ready"
    frame_ready = frame_lane["status"] == "ready"
    homography_ready = homography_lane["status"] == "ready"
    stability_ready = stability_lane["status"] == "ready"
    trajectory_ready = trajectory_lane["status"] == "ready"
    metric_scale = scene_has_metric_scale(scene_card)
    level, wording, missing = claim_level(
        scene_ready,
        frame_ready,
        homography_ready,
        stability_ready,
        trajectory_ready,
        metric_scale,
    )

    external_status = "ready" if scene_ready and frame_ready else "blocked"
    external_summary = (
        "External baseline run plans can be generated from this scene and frame manifest."
        if external_status == "ready"
        else "External baseline planning is blocked until scene and frame ingestion pass."
    )
    lanes = {
        "scene_registration": scene_lane,
        "frame_ingestion": frame_lane,
        "homography_annotation": points_lane,
        "single_frame_geometry": homography_lane,
        "temporal_stability": stability_lane,
        "track_annotation": tracks_lane,
        "trajectory_sensitivity": trajectory_lane,
        "external_baseline_planning": make_lane(
            external_status,
            external_summary,
            next_actions=[
                f"Generate run plans for {', '.join(args.external_methods)}."
            ]
            if external_status == "ready"
            else ["Complete scene and frame ingestion first."],
        ),
    }
    overall_status = "ready_for_first_baselines" if scene_ready and frame_ready else "blocked"
    if scene_ready and frame_ready and not homography_ready:
        overall_status = "ready_for_annotation_and_baseline_planning"
    if scene_ready and frame_ready and homography_ready:
        overall_status = "ready_for_geometry_review"

    input_paths = [args.scene_card]
    input_paths.extend(
        path
        for path in [
            args.frame_manifest,
            args.homography_points,
            args.stability_result,
            args.tracks,
            args.trajectory_sensitivity,
            *args.homography_results,
        ]
        if path
    )
    report = {
        "date": args.date,
        "scene_id": scene_id,
        "overall_status": overall_status,
        "claim_ceiling": {
            "level": level,
            "wording": wording,
            "missing_for_next_level": missing,
            "metric_scale_available": metric_scale,
        },
        "inputs": {
            "scene_card": file_record(args.scene_card),
            "frame_manifest": file_record(args.frame_manifest) if args.frame_manifest else None,
            "homography_points": file_record(args.homography_points) if args.homography_points else None,
            "homography_results": [file_record(path) for path in args.homography_results],
            "stability_result": file_record(args.stability_result) if args.stability_result else None,
            "tracks": file_record(args.tracks) if args.tracks else None,
            "trajectory_sensitivity": file_record(args.trajectory_sensitivity) if args.trajectory_sensitivity else None,
        },
        "counts": {
            "frames": len(frame_paths),
            "homography_results": len(homography_results),
            "tracks": len(tracks.get("tracks", [])) if isinstance(tracks, dict) else 0,
        },
        "lanes": lanes,
        "recommended_commands": command_list(scene_id, args),
        "provenance": build_provenance(
            __file__,
            inputs=input_paths,
            declared_outputs=[args.output_json, args.output_md] if args.output_md else [args.output_json],
            extra={"scene_id": scene_id, "overall_status": overall_status, "claim_level": level},
        ),
    }

    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(report, f, indent=2)
    if args.output_md:
        output_md = Path(args.output_md)
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(report))

    print(f"Wrote scene readiness report: {output_json}")
    if args.output_md:
        print(f"Wrote scene readiness Markdown: {args.output_md}")
    print(f"Overall status: {overall_status}")
    print(f"Claim ceiling level: {level}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
