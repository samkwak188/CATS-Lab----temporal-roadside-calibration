#!/usr/bin/env python3
"""Score drift between homography result files on shared image anchors."""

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
        description="Compare image-to-world homographies by measuring anchor displacement."
    )
    parser.add_argument(
        "--results",
        nargs="+",
        required=True,
        help="Homography JSON files produced by scripts/compute_homography.py.",
    )
    parser.add_argument("--output", required=True, help="Output JSON path for stability metrics.")
    parser.add_argument(
        "--anchors",
        help="Optional JSON file containing image anchors as a list, anchors, or image_points.",
    )
    parser.add_argument("--image-width", type=float, help="Image width for generated grid anchors.")
    parser.add_argument("--image-height", type=float, help="Image height for generated grid anchors.")
    parser.add_argument("--grid-cols", type=int, default=5, help="Columns for generated anchor grid.")
    parser.add_argument("--grid-rows", type=int, default=4, help="Rows for generated anchor grid.")
    parser.add_argument(
        "--grid-margin-ratio",
        type=float,
        default=0.1,
        help="Fractional border margin used when generating grid anchors.",
    )
    parser.add_argument(
        "--reference-index",
        type=int,
        default=0,
        help="Index of the result used as the reference homography.",
    )
    parser.add_argument(
        "--warn-mean-world-units",
        type=float,
        help="Add a warning if mean displacement from reference exceeds this value.",
    )
    parser.add_argument(
        "--warn-max-world-units",
        type=float,
        help="Add a warning if max displacement from reference exceeds this value.",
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


def parse_points(value: object, label: str) -> list[Point]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a list")
    points: list[Point] = []
    for idx, item in enumerate(value):
        if not isinstance(item, list) or len(item) != 2:
            raise ValueError(f"{label}[{idx}] must be a 2-element list")
        points.append(
            (
                finite_float(item[0], f"{label}[{idx}][0]"),
                finite_float(item[1], f"{label}[{idx}][1]"),
            )
        )
    if not points:
        raise ValueError(f"{label} must contain at least one point")
    return points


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


def load_result(path: Path) -> dict[str, Any]:
    data = load_json(path)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: result must be a JSON object")
    return {
        "path": str(path),
        "source_points": data.get("source_points"),
        "method": data.get("method"),
        "homography": parse_homography(data.get("homography_img_to_world"), path),
        "mean_reprojection_error_world_units": data.get("mean_reprojection_error_world_units"),
        "max_reprojection_error_world_units": data.get("max_reprojection_error_world_units"),
    }


def generate_grid(width: float, height: float, cols: int, rows: int, margin_ratio: float) -> list[Point]:
    if width <= 0 or height <= 0:
        raise ValueError("image width and height must be positive")
    if cols < 2 or rows < 2:
        raise ValueError("grid-cols and grid-rows must both be at least 2")
    if margin_ratio < 0 or margin_ratio >= 0.5:
        raise ValueError("grid-margin-ratio must be in [0, 0.5)")

    min_x = width * margin_ratio
    max_x = width * (1.0 - margin_ratio)
    min_y = height * margin_ratio
    max_y = height * (1.0 - margin_ratio)

    anchors: list[Point] = []
    for row in range(rows):
        y = min_y + (max_y - min_y) * row / (rows - 1)
        for col in range(cols):
            x = min_x + (max_x - min_x) * col / (cols - 1)
            anchors.append((x, y))
    return anchors


def resolve_source_points(result: dict[str, Any], result_path: Path) -> Path:
    source = result.get("source_points")
    if not isinstance(source, str) or not source:
        raise ValueError("no anchors were provided and the reference result has no source_points path")
    source_path = Path(source)
    if source_path.exists():
        return source_path
    relative_path = result_path.parent / source_path
    if relative_path.exists():
        return relative_path
    raise ValueError(f"could not find source point file for anchors: {source}")


def load_anchors(args: argparse.Namespace, reference_result: dict[str, Any], reference_path: Path) -> list[Point]:
    if args.anchors:
        data = load_json(Path(args.anchors))
        if isinstance(data, dict):
            if "anchors" in data:
                return parse_points(data["anchors"], "anchors")
            if "image_points" in data:
                return parse_points(data["image_points"], "image_points")
        return parse_points(data, "anchors")

    if args.image_width is not None or args.image_height is not None:
        if args.image_width is None or args.image_height is None:
            raise ValueError("--image-width and --image-height must be provided together")
        return generate_grid(
            args.image_width,
            args.image_height,
            args.grid_cols,
            args.grid_rows,
            args.grid_margin_ratio,
        )

    source_path = resolve_source_points(reference_result, reference_path)
    data = load_json(source_path)
    if not isinstance(data, dict) or "image_points" not in data:
        raise ValueError(f"{source_path}: expected image_points for default anchors")
    return parse_points(data["image_points"], "image_points")


def transform_point(point: Point, matrix: Matrix3) -> Point:
    x, y = point
    denominator = matrix[2][0] * x + matrix[2][1] * y + matrix[2][2]
    if abs(denominator) < 1e-12:
        raise ValueError(f"homography denominator is near zero for anchor {point}")
    world_x = (matrix[0][0] * x + matrix[0][1] * y + matrix[0][2]) / denominator
    world_y = (matrix[1][0] * x + matrix[1][1] * y + matrix[1][2]) / denominator
    if not math.isfinite(world_x) or not math.isfinite(world_y):
        raise ValueError(f"homography produced non-finite world point for anchor {point}")
    return (world_x, world_y)


def transform_points(points: list[Point], matrix: Matrix3) -> list[Point]:
    return [transform_point(point, matrix) for point in points]


def percentile(sorted_values: list[float], pct: float) -> float:
    if not sorted_values:
        return 0.0
    if len(sorted_values) == 1:
        return sorted_values[0]
    position = (len(sorted_values) - 1) * pct / 100.0
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return sorted_values[lower]
    weight = position - lower
    return sorted_values[lower] * (1.0 - weight) + sorted_values[upper] * weight


def displacement_stats(a_points: list[Point], b_points: list[Point]) -> dict[str, float]:
    if len(a_points) != len(b_points):
        raise ValueError("point lists must have the same length")
    distances = [
        math.hypot(a_point[0] - b_point[0], a_point[1] - b_point[1])
        for a_point, b_point in zip(a_points, b_points)
    ]
    distances_sorted = sorted(distances)
    mean_value = sum(distances) / len(distances) if distances else 0.0
    return {
        "mean_displacement_world_units": mean_value,
        "median_displacement_world_units": percentile(distances_sorted, 50.0),
        "p95_displacement_world_units": percentile(distances_sorted, 95.0),
        "max_displacement_world_units": max(distances) if distances else 0.0,
    }


def warning_messages(
    per_result: list[dict[str, Any]],
    warn_mean: float | None,
    warn_max: float | None,
) -> list[str]:
    warnings: list[str] = []
    for item in per_result:
        path = item["path"]
        if warn_mean is not None and item["mean_displacement_world_units"] > warn_mean:
            warnings.append(
                f"{path}: mean displacement {item['mean_displacement_world_units']:.6f} exceeds {warn_mean:.6f}"
            )
        if warn_max is not None and item["max_displacement_world_units"] > warn_max:
            warnings.append(
                f"{path}: max displacement {item['max_displacement_world_units']:.6f} exceeds {warn_max:.6f}"
            )
    return warnings


def main() -> int:
    args = parse_args()
    result_paths = [Path(path) for path in args.results]
    if args.reference_index < 0 or args.reference_index >= len(result_paths):
        print("ERROR: reference-index is outside the results list", file=sys.stderr)
        return 2

    try:
        results = [load_result(path) for path in result_paths]
        anchors = load_anchors(args, results[args.reference_index], result_paths[args.reference_index])
        world_by_result = [transform_points(anchors, result["homography"]) for result in results]
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    reference_world = world_by_result[args.reference_index]
    per_result: list[dict[str, Any]] = []
    for idx, result in enumerate(results):
        stats = displacement_stats(reference_world, world_by_result[idx])
        per_result.append(
            {
                "index": idx,
                "path": result["path"],
                "method": result["method"],
                "source_points": result["source_points"],
                "mean_reprojection_error_world_units": result["mean_reprojection_error_world_units"],
                "max_reprojection_error_world_units": result["max_reprojection_error_world_units"],
                **stats,
            }
        )

    consecutive_drift: list[dict[str, Any]] = []
    for idx in range(1, len(results)):
        stats = displacement_stats(world_by_result[idx - 1], world_by_result[idx])
        consecutive_drift.append(
            {
                "from_index": idx - 1,
                "to_index": idx,
                "from_path": results[idx - 1]["path"],
                "to_path": results[idx]["path"],
                **stats,
            }
        )

    warnings = warning_messages(per_result, args.warn_mean_world_units, args.warn_max_world_units)
    output = {
        "reference_index": args.reference_index,
        "reference_path": results[args.reference_index]["path"],
        "anchor_count": len(anchors),
        "anchors_image_points": [[point[0], point[1]] for point in anchors],
        "per_result_vs_reference": per_result,
        "consecutive_drift": consecutive_drift,
        "warnings": warnings,
    }

    output_path = Path(args.output)
    provenance_inputs: list[Path] = result_paths[:]
    if args.anchors:
        provenance_inputs.append(Path(args.anchors))
    output["provenance"] = build_provenance(
        __file__,
        inputs=provenance_inputs,
        declared_outputs=[output_path],
        extra={
            "reference_index": args.reference_index,
            "anchor_source": args.anchors or "reference source_points or generated grid",
            "image_width": args.image_width,
            "image_height": args.image_height,
            "grid_cols": args.grid_cols,
            "grid_rows": args.grid_rows,
            "grid_margin_ratio": args.grid_margin_ratio,
            "warn_mean_world_units": args.warn_mean_world_units,
            "warn_max_world_units": args.warn_max_world_units,
        },
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(output, f, indent=2)

    print(f"Wrote homography stability metrics: {output_path}")
    print(f"Reference: {output['reference_path']}")
    print(f"Anchors: {output['anchor_count']}")
    if warnings:
        for warning in warnings:
            print(f"WARNING: {warning}")
    return 5 if warnings and args.fail_on_warning else 0


if __name__ == "__main__":
    raise SystemExit(main())
