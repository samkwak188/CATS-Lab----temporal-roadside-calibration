#!/usr/bin/env python3
"""Measure downstream trajectory-feature sensitivity to homography choices."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance


Point = tuple[float, float]
Matrix3 = list[list[float]]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Project image tracks with homographies and compare speed/braking/TTC features."
    )
    parser.add_argument("--tracks", required=True, help="Track JSON with image-space points.")
    parser.add_argument(
        "--homographies",
        nargs="+",
        required=True,
        help="Homography JSON files. The first file is the reference.",
    )
    parser.add_argument("--output", required=True, help="Output sensitivity JSON path.")
    parser.add_argument(
        "--longitudinal-axis",
        nargs=2,
        type=float,
        default=[0.0, 1.0],
        metavar=("X", "Y"),
        help="World-axis direction used for longitudinal speed, TTC, and THW.",
    )
    parser.add_argument(
        "--warn-speed-delta",
        type=float,
        help="Warn when a track mean-speed delta from reference exceeds this value.",
    )
    parser.add_argument(
        "--warn-position-rmse",
        type=float,
        help="Warn when projected sample position RMSE from reference exceeds this value.",
    )
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Exit nonzero when threshold warnings are produced.",
    )
    return parser.parse_args()


def finite_float(value: object, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be numeric") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite")
    return number


def load_json(path: Path) -> Any:
    try:
        with path.open("r") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read {path}: {exc}") from exc


def parse_homography(value: object, path: Path) -> Matrix3:
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError(f"{path}: homography_img_to_world must be a 3x3 list")
    matrix: Matrix3 = []
    for row_idx, row in enumerate(value):
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError(f"{path}: homography row {row_idx} must contain 3 values")
        matrix.append([finite_float(cell, f"{path}: H[{row_idx}]") for cell in row])
    return matrix


def load_homography(path: Path) -> dict[str, Any]:
    data = load_json(path)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: homography result must be a JSON object")
    return {
        "path": str(path),
        "method": data.get("method"),
        "source_points": data.get("source_points"),
        "homography": parse_homography(data.get("homography_img_to_world"), path),
    }


def parse_point(value: object, label: str) -> Point:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{label} must be a 2-element list")
    return (finite_float(value[0], f"{label}[0]"), finite_float(value[1], f"{label}[1]"))


def load_tracks(path: Path) -> dict[str, Any]:
    data = load_json(path)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: track file must be a JSON object")
    tracks = data.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        raise ValueError(f"{path}: tracks must be a non-empty list")

    parsed_tracks: list[dict[str, Any]] = []
    for track_idx, track in enumerate(tracks):
        if not isinstance(track, dict):
            raise ValueError(f"tracks[{track_idx}] must be a JSON object")
        track_id = track.get("track_id")
        if not isinstance(track_id, str) or not track_id:
            raise ValueError(f"tracks[{track_idx}].track_id must be a non-empty string")
        samples = track.get("samples")
        if not isinstance(samples, list) or len(samples) < 2:
            raise ValueError(f"{track_id}: samples must contain at least two points")
        parsed_samples = []
        previous_time: float | None = None
        for sample_idx, sample in enumerate(samples):
            if not isinstance(sample, dict):
                raise ValueError(f"{track_id}.samples[{sample_idx}] must be a JSON object")
            time_sec = finite_float(sample.get("time_sec"), f"{track_id}.samples[{sample_idx}].time_sec")
            if previous_time is not None and time_sec <= previous_time:
                raise ValueError(f"{track_id}: sample times must be strictly increasing")
            previous_time = time_sec
            parsed_samples.append(
                {
                    "time_sec": time_sec,
                    "image_point": parse_point(sample.get("image_point"), f"{track_id}.samples[{sample_idx}].image_point"),
                }
            )
        parsed_tracks.append({"track_id": track_id, "samples": parsed_samples})

    pairwise_ttc = data.get("pairwise_ttc", [])
    if pairwise_ttc is None:
        pairwise_ttc = []
    if not isinstance(pairwise_ttc, list):
        raise ValueError("pairwise_ttc must be a list when present")
    parsed_pairs = []
    track_ids = {track["track_id"] for track in parsed_tracks}
    for pair_idx, pair in enumerate(pairwise_ttc):
        if not isinstance(pair, dict):
            raise ValueError(f"pairwise_ttc[{pair_idx}] must be a JSON object")
        follower = pair.get("follower_track_id")
        leader = pair.get("leader_track_id")
        if follower not in track_ids or leader not in track_ids:
            raise ValueError(f"pairwise_ttc[{pair_idx}] references unknown track IDs")
        parsed_pairs.append({"follower_track_id": follower, "leader_track_id": leader})

    return {
        "description": data.get("description"),
        "units": data.get("units"),
        "tracks": parsed_tracks,
        "pairwise_ttc": parsed_pairs,
    }


def normalize_axis(axis: list[float]) -> Point:
    x, y = axis
    norm = math.hypot(x, y)
    if norm <= 1e-12:
        raise ValueError("longitudinal axis must have nonzero length")
    return (x / norm, y / norm)


def transform_point(point: Point, matrix: Matrix3) -> Point:
    x, y = point
    denominator = matrix[2][0] * x + matrix[2][1] * y + matrix[2][2]
    if abs(denominator) < 1e-12:
        raise ValueError(f"homography denominator is near zero for point {point}")
    world_x = (matrix[0][0] * x + matrix[0][1] * y + matrix[0][2]) / denominator
    world_y = (matrix[1][0] * x + matrix[1][1] * y + matrix[1][2]) / denominator
    if not math.isfinite(world_x) or not math.isfinite(world_y):
        raise ValueError(f"homography produced non-finite world point for {point}")
    return (world_x, world_y)


def dot(point: Point, axis: Point) -> float:
    return point[0] * axis[0] + point[1] * axis[1]


def mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def max_abs(values: list[float]) -> float | None:
    return max((abs(value) for value in values), default=None)


def compute_velocity_samples(samples: list[dict[str, Any]], axis: Point) -> list[dict[str, Any]]:
    velocities = []
    for idx in range(len(samples) - 1):
        current = samples[idx]
        nxt = samples[idx + 1]
        dt = nxt["time_sec"] - current["time_sec"]
        if dt <= 0:
            continue
        dx = nxt["world_point"][0] - current["world_point"][0]
        dy = nxt["world_point"][1] - current["world_point"][1]
        speed = math.hypot(dx, dy) / dt
        longitudinal_speed = dot((dx / dt, dy / dt), axis)
        velocities.append(
            {
                "start_time_sec": current["time_sec"],
                "end_time_sec": nxt["time_sec"],
                "mid_time_sec": (current["time_sec"] + nxt["time_sec"]) / 2.0,
                "speed_world_units_per_sec": speed,
                "longitudinal_speed_world_units_per_sec": longitudinal_speed,
            }
        )
    return velocities


def compute_accelerations(velocities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    accelerations = []
    for idx in range(len(velocities) - 1):
        current = velocities[idx]
        nxt = velocities[idx + 1]
        dt = nxt["mid_time_sec"] - current["mid_time_sec"]
        if dt <= 0:
            continue
        accelerations.append(
            {
                "start_mid_time_sec": current["mid_time_sec"],
                "end_mid_time_sec": nxt["mid_time_sec"],
                "acceleration_world_units_per_sec2": (
                    nxt["speed_world_units_per_sec"] - current["speed_world_units_per_sec"]
                )
                / dt,
                "longitudinal_acceleration_world_units_per_sec2": (
                    nxt["longitudinal_speed_world_units_per_sec"]
                    - current["longitudinal_speed_world_units_per_sec"]
                )
                / dt,
            }
        )
    return accelerations


def summarize_track(track: dict[str, Any], matrix: Matrix3, axis: Point) -> dict[str, Any]:
    samples = []
    for sample in track["samples"]:
        world_point = transform_point(sample["image_point"], matrix)
        samples.append(
            {
                "time_sec": sample["time_sec"],
                "image_point": list(sample["image_point"]),
                "world_point": list(world_point),
                "longitudinal_position_world_units": dot(world_point, axis),
            }
        )

    velocities = compute_velocity_samples(samples, axis)
    accelerations = compute_accelerations(velocities)
    speeds = [item["speed_world_units_per_sec"] for item in velocities]
    longitudinal_speeds = [item["longitudinal_speed_world_units_per_sec"] for item in velocities]
    acceleration_values = [item["acceleration_world_units_per_sec2"] for item in accelerations]
    longitudinal_acceleration_values = [
        item["longitudinal_acceleration_world_units_per_sec2"] for item in accelerations
    ]
    path_length = sum(
        math.hypot(
            samples[idx + 1]["world_point"][0] - samples[idx]["world_point"][0],
            samples[idx + 1]["world_point"][1] - samples[idx]["world_point"][1],
        )
        for idx in range(len(samples) - 1)
    )
    return {
        "track_id": track["track_id"],
        "samples": samples,
        "velocities": velocities,
        "accelerations": accelerations,
        "summary": {
            "sample_count": len(samples),
            "duration_sec": samples[-1]["time_sec"] - samples[0]["time_sec"],
            "path_length_world_units": path_length,
            "mean_speed_world_units_per_sec": mean(speeds),
            "max_speed_world_units_per_sec": max(speeds) if speeds else None,
            "mean_longitudinal_speed_world_units_per_sec": mean(longitudinal_speeds),
            "mean_abs_acceleration_world_units_per_sec2": mean([abs(value) for value in acceleration_values]),
            "max_abs_acceleration_world_units_per_sec2": max_abs(acceleration_values),
            "mean_abs_longitudinal_acceleration_world_units_per_sec2": mean(
                [abs(value) for value in longitudinal_acceleration_values]
            ),
            "max_abs_longitudinal_acceleration_world_units_per_sec2": max_abs(
                longitudinal_acceleration_values
            ),
        },
    }


def velocity_at_time(track_result: dict[str, Any], time_sec: float) -> dict[str, Any] | None:
    for velocity in track_result["velocities"]:
        if velocity["start_time_sec"] <= time_sec <= velocity["end_time_sec"]:
            return velocity
    return None


def sample_by_time(track_result: dict[str, Any]) -> dict[float, dict[str, Any]]:
    return {sample["time_sec"]: sample for sample in track_result["samples"]}


def compute_pairwise_features(
    tracks_by_id: dict[str, dict[str, Any]],
    pairs: list[dict[str, str]],
    axis: Point,
) -> list[dict[str, Any]]:
    pairwise = []
    for pair in pairs:
        follower = tracks_by_id[pair["follower_track_id"]]
        leader = tracks_by_id[pair["leader_track_id"]]
        follower_samples = sample_by_time(follower)
        leader_samples = sample_by_time(leader)
        shared_times = sorted(set(follower_samples) & set(leader_samples))
        samples = []
        ttc_values = []
        thw_values = []
        for time_sec in shared_times:
            follower_sample = follower_samples[time_sec]
            leader_sample = leader_samples[time_sec]
            gap = (
                leader_sample["longitudinal_position_world_units"]
                - follower_sample["longitudinal_position_world_units"]
            )
            follower_velocity = velocity_at_time(follower, time_sec)
            leader_velocity = velocity_at_time(leader, time_sec)
            follower_speed = (
                follower_velocity["longitudinal_speed_world_units_per_sec"] if follower_velocity else None
            )
            leader_speed = leader_velocity["longitudinal_speed_world_units_per_sec"] if leader_velocity else None
            closing_speed = None
            ttc = None
            thw = None
            if follower_speed is not None and leader_speed is not None:
                closing_speed = follower_speed - leader_speed
                if gap > 0 and closing_speed > 1e-12:
                    ttc = gap / closing_speed
            if follower_speed is not None and gap > 0 and follower_speed > 1e-12:
                thw = gap / follower_speed
            if ttc is not None:
                ttc_values.append(ttc)
            if thw is not None:
                thw_values.append(thw)
            samples.append(
                {
                    "time_sec": time_sec,
                    "longitudinal_gap_world_units": gap,
                    "follower_longitudinal_speed_world_units_per_sec": follower_speed,
                    "leader_longitudinal_speed_world_units_per_sec": leader_speed,
                    "closing_speed_world_units_per_sec": closing_speed,
                    "ttc_sec": ttc,
                    "thw_sec": thw,
                }
            )
        pairwise.append(
            {
                "follower_track_id": pair["follower_track_id"],
                "leader_track_id": pair["leader_track_id"],
                "samples": samples,
                "summary": {
                    "shared_sample_count": len(samples),
                    "min_ttc_sec": min(ttc_values) if ttc_values else None,
                    "mean_ttc_sec": mean(ttc_values),
                    "min_thw_sec": min(thw_values) if thw_values else None,
                    "mean_thw_sec": mean(thw_values),
                },
            }
        )
    return pairwise


def analyze_homography(
    homography: dict[str, Any],
    tracks: list[dict[str, Any]],
    pairs: list[dict[str, str]],
    axis: Point,
) -> dict[str, Any]:
    track_results = [
        summarize_track(track, homography["homography"], axis)
        for track in tracks
    ]
    tracks_by_id = {track["track_id"]: track for track in track_results}
    return {
        "path": homography["path"],
        "method": homography["method"],
        "source_points": homography["source_points"],
        "tracks": track_results,
        "pairwise_ttc_thw": compute_pairwise_features(tracks_by_id, pairs, axis),
    }


def rmse(values: list[float]) -> float | None:
    if not values:
        return None
    return math.sqrt(sum(value * value for value in values) / len(values))


def compare_to_reference(reference: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    ref_tracks = {track["track_id"]: track for track in reference["tracks"]}
    comparisons = []
    position_errors = []
    speed_deltas = []
    for track in current["tracks"]:
        ref_track = ref_tracks[track["track_id"]]
        ref_samples = sample_by_time(ref_track)
        sample_errors = []
        for sample in track["samples"]:
            ref_sample = ref_samples.get(sample["time_sec"])
            if not ref_sample:
                continue
            error = math.hypot(
                sample["world_point"][0] - ref_sample["world_point"][0],
                sample["world_point"][1] - ref_sample["world_point"][1],
            )
            sample_errors.append(error)
            position_errors.append(error)
        ref_mean_speed = ref_track["summary"]["mean_speed_world_units_per_sec"]
        cur_mean_speed = track["summary"]["mean_speed_world_units_per_sec"]
        mean_speed_delta = None
        if ref_mean_speed is not None and cur_mean_speed is not None:
            mean_speed_delta = cur_mean_speed - ref_mean_speed
            speed_deltas.append(mean_speed_delta)
        comparisons.append(
            {
                "track_id": track["track_id"],
                "position_rmse_world_units": rmse(sample_errors),
                "max_position_error_world_units": max(sample_errors) if sample_errors else None,
                "mean_speed_delta_world_units_per_sec": mean_speed_delta,
            }
        )
    return {
        "path": current["path"],
        "track_comparisons": comparisons,
        "overall_position_rmse_world_units": rmse(position_errors),
        "max_position_error_world_units": max(position_errors) if position_errors else None,
        "max_abs_mean_speed_delta_world_units_per_sec": max_abs(speed_deltas),
    }


def warning_messages(
    comparisons: list[dict[str, Any]],
    warn_speed_delta: float | None,
    warn_position_rmse: float | None,
) -> list[str]:
    warnings = []
    for comparison in comparisons:
        path = comparison["path"]
        speed_delta = comparison["max_abs_mean_speed_delta_world_units_per_sec"]
        position_rmse = comparison["overall_position_rmse_world_units"]
        if warn_speed_delta is not None and speed_delta is not None and speed_delta > warn_speed_delta:
            warnings.append(
                f"{path}: max mean-speed delta {speed_delta:.6f} exceeds {warn_speed_delta:.6f}"
            )
        if warn_position_rmse is not None and position_rmse is not None and position_rmse > warn_position_rmse:
            warnings.append(
                f"{path}: position RMSE {position_rmse:.6f} exceeds {warn_position_rmse:.6f}"
            )
    return warnings


def main() -> int:
    args = parse_args()
    track_path = Path(args.tracks)
    homography_paths = [Path(path) for path in args.homographies]
    output_path = Path(args.output)

    try:
        axis = normalize_axis(args.longitudinal_axis)
        track_data = load_tracks(track_path)
        homographies = [load_homography(path) for path in homography_paths]
        analyses = [
            analyze_homography(homography, track_data["tracks"], track_data["pairwise_ttc"], axis)
            for homography in homographies
        ]
        reference = analyses[0]
        comparisons = [compare_to_reference(reference, analysis) for analysis in analyses]
        warnings = warning_messages(comparisons, args.warn_speed_delta, args.warn_position_rmse)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    output = {
        "track_source": str(track_path),
        "homography_sources": [str(path) for path in homography_paths],
        "reference_homography": str(homography_paths[0]),
        "longitudinal_axis_world": list(axis),
        "track_units": track_data["units"],
        "homography_analyses": analyses,
        "sensitivity_vs_reference": comparisons,
        "warnings": warnings,
        "interpretation_note": (
            "Feature changes quantify sensitivity to calibration assumptions. Synthetic perturbation results "
            "are software and metric checks, not real-world calibration evidence."
        ),
        "provenance": build_provenance(
            __file__,
            inputs=[track_path, *homography_paths],
            declared_outputs=[output_path],
            extra={
                "longitudinal_axis_world": list(axis),
                "warn_speed_delta": args.warn_speed_delta,
                "warn_position_rmse": args.warn_position_rmse,
            },
        ),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(output, f, indent=2)

    print(f"Wrote trajectory sensitivity: {output_path}")
    print(f"Homographies compared: {len(homography_paths)}")
    print(f"Tracks analyzed: {len(track_data['tracks'])}")
    print(f"Warnings: {len(warnings)}")
    if warnings:
        for warning in warnings:
            print(f"WARNING: {warning}")
    if warnings and args.fail_on_warning:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
