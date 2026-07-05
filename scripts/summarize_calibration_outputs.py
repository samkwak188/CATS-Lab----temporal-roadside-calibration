#!/usr/bin/env python3
"""Summarize homography and stability JSON outputs into tables."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize calibration output JSON files into Markdown and CSV tables."
    )
    parser.add_argument(
        "--inputs",
        nargs="+",
        required=True,
        help="Homography or stability JSON files to summarize.",
    )
    parser.add_argument("--markdown", help="Output Markdown report path.")
    parser.add_argument("--csv", help="Output CSV summary path.")
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return data


def as_float(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return float(value)
    return None


def fmt(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def perturbation_label(data: dict[str, Any]) -> str:
    perturbation = data.get("perturbation")
    if isinstance(perturbation, dict):
        label = perturbation.get("label")
        if isinstance(label, str):
            return label
    return ""


def perturbation_summary(data: dict[str, Any]) -> str:
    perturbation = data.get("perturbation")
    if not isinstance(perturbation, dict):
        return ""
    parts: list[str] = []
    translation = perturbation.get("image_translate_pixels")
    if isinstance(translation, list) and len(translation) == 2:
        parts.append(f"translate={translation[0]},{translation[1]}px")
    rotation = perturbation.get("image_rotation_clockwise_degrees")
    if isinstance(rotation, (int, float)) and rotation:
        parts.append(f"rotate={rotation}deg")
    scale = perturbation.get("image_scale")
    if isinstance(scale, (int, float)) and scale != 1.0:
        parts.append(f"scale={scale}")
    return "; ".join(parts)


def summarize_homography(path: Path, data: dict[str, Any]) -> dict[str, Any]:
    return {
        "path": str(path),
        "kind": "homography",
        "method": data.get("method"),
        "source_points": data.get("source_points"),
        "num_points": data.get("num_points"),
        "num_inliers": data.get("num_inliers"),
        "mean_reprojection_error_world_units": as_float(data.get("mean_reprojection_error_world_units")),
        "max_reprojection_error_world_units": as_float(data.get("max_reprojection_error_world_units")),
        "perturbation_label": perturbation_label(data),
        "perturbation_summary": perturbation_summary(data),
        "reference_path": "",
        "anchor_count": "",
        "result_count": "",
        "max_mean_displacement_world_units": "",
        "max_p95_displacement_world_units": "",
        "max_displacement_world_units": "",
        "warning_count": "",
    }


def max_metric(items: list[dict[str, Any]], key: str) -> float | None:
    values = [as_float(item.get(key)) for item in items]
    numeric_values = [value for value in values if value is not None]
    if not numeric_values:
        return None
    return max(numeric_values)


def summarize_stability(path: Path, data: dict[str, Any]) -> dict[str, Any]:
    per_result = data.get("per_result_vs_reference")
    if not isinstance(per_result, list):
        per_result = []
    rows = [item for item in per_result if isinstance(item, dict)]
    warnings = data.get("warnings")
    warning_count = len(warnings) if isinstance(warnings, list) else 0
    return {
        "path": str(path),
        "kind": "stability",
        "method": "",
        "source_points": "",
        "num_points": "",
        "num_inliers": "",
        "mean_reprojection_error_world_units": "",
        "max_reprojection_error_world_units": "",
        "perturbation_label": "",
        "perturbation_summary": "",
        "reference_path": data.get("reference_path"),
        "anchor_count": data.get("anchor_count"),
        "result_count": len(rows),
        "max_mean_displacement_world_units": max_metric(rows, "mean_displacement_world_units"),
        "max_p95_displacement_world_units": max_metric(rows, "p95_displacement_world_units"),
        "max_displacement_world_units": max_metric(rows, "max_displacement_world_units"),
        "warning_count": warning_count,
    }


def classify_and_summarize(path: Path) -> dict[str, Any]:
    data = load_json(path)
    if "per_result_vs_reference" in data:
        return summarize_stability(path, data)
    if "homography_img_to_world" in data:
        return summarize_homography(path, data)
    raise ValueError(f"{path}: unrecognized calibration output JSON")


CSV_FIELDS = [
    "path",
    "kind",
    "method",
    "source_points",
    "num_points",
    "num_inliers",
    "mean_reprojection_error_world_units",
    "max_reprojection_error_world_units",
    "perturbation_label",
    "perturbation_summary",
    "reference_path",
    "anchor_count",
    "result_count",
    "max_mean_displacement_world_units",
    "max_p95_displacement_world_units",
    "max_displacement_world_units",
    "warning_count",
]


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in CSV_FIELDS})


def markdown_table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(fmt(value) for value in row) + " |")
    return "\n".join(lines)


def write_markdown(path: Path, rows: list[dict[str, Any]], provenance: dict[str, Any]) -> None:
    homographies = [row for row in rows if row["kind"] == "homography"]
    stability = [row for row in rows if row["kind"] == "stability"]

    sections: list[str] = [
        "# Calibration Output Summary",
        "",
        "Generated by `scripts/summarize_calibration_outputs.py`.",
        "",
        f"Input files: {len(rows)}",
        "",
    ]

    sections.append("## Homography Results")
    sections.append("")
    if homographies:
        sections.append(
            markdown_table(
                [
                    "Path",
                    "Method",
                    "Points",
                    "Inliers",
                    "Mean Reproj",
                    "Max Reproj",
                    "Perturbation",
                ],
                [
                    [
                        row["path"],
                        row["method"],
                        row["num_points"],
                        row["num_inliers"],
                        row["mean_reprojection_error_world_units"],
                        row["max_reprojection_error_world_units"],
                        row["perturbation_label"] or row["perturbation_summary"],
                    ]
                    for row in homographies
                ],
            )
        )
    else:
        sections.append("No homography result files were recognized.")
    sections.append("")

    sections.append("## Stability Results")
    sections.append("")
    if stability:
        sections.append(
            markdown_table(
                [
                    "Path",
                    "Reference",
                    "Anchors",
                    "Results",
                    "Max Mean Drift",
                    "Max P95 Drift",
                    "Max Drift",
                    "Warnings",
                ],
                [
                    [
                        row["path"],
                        row["reference_path"],
                        row["anchor_count"],
                        row["result_count"],
                        row["max_mean_displacement_world_units"],
                        row["max_p95_displacement_world_units"],
                        row["max_displacement_world_units"],
                        row["warning_count"],
                    ]
                    for row in stability
                ],
            )
        )
    else:
        sections.append("No stability result files were recognized.")
    sections.append("")

    sections.append("## Provenance")
    sections.append("")
    sections.append(f"- Created UTC: `{provenance['created_utc']}`")
    sections.append(f"- CWD: `{provenance['cwd']}`")
    sections.append(f"- Script SHA256: `{provenance['script'].get('sha256', '')}`")
    sections.append("")

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        f.write("\n".join(sections))


def main() -> int:
    args = parse_args()
    if not args.markdown and not args.csv:
        print("ERROR: provide --markdown, --csv, or both", file=sys.stderr)
        return 2

    try:
        rows = [classify_and_summarize(Path(input_path)) for input_path in args.inputs]
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    provenance = build_provenance(
        __file__,
        inputs=[Path(input_path) for input_path in args.inputs],
        declared_outputs=[
            *([Path(args.csv)] if args.csv else []),
            *([Path(args.markdown)] if args.markdown else []),
        ],
        extra={"input_count": len(rows)},
    )

    if args.csv:
        write_csv(Path(args.csv), rows)
        print(f"Wrote CSV summary: {args.csv}")
    if args.markdown:
        write_markdown(Path(args.markdown), rows, provenance)
        print(f"Wrote Markdown summary: {args.markdown}")
    print(f"Summarized files: {len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
