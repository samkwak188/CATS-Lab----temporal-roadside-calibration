#!/usr/bin/env python3
"""Create controlled homography variants for drift and sensitivity tests."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance


Matrix3 = list[list[float]]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Compose an image-to-world homography with a controlled image-space "
            "perturbation. The perturbation maps perturbed image coordinates back "
            "into the reference image coordinate frame before world projection."
        )
    )
    parser.add_argument("--input", required=True, help="Input homography JSON.")
    parser.add_argument("--output", required=True, help="Output perturbed homography JSON.")
    parser.add_argument("--label", default="synthetic_perturbation", help="Perturbation label.")
    parser.add_argument(
        "--image-translate",
        nargs=2,
        type=float,
        metavar=("DX", "DY"),
        default=(0.0, 0.0),
        help=(
            "Simulated image translation in pixels. If image content moves by DX,DY, "
            "the generated homography maps new coordinates through -DX,-DY first."
        ),
    )
    parser.add_argument(
        "--image-rotation-deg",
        type=float,
        default=0.0,
        help="Simulated clockwise image rotation in degrees around --center.",
    )
    parser.add_argument(
        "--image-scale",
        type=float,
        default=1.0,
        help="Simulated isotropic image scale around --center.",
    )
    parser.add_argument(
        "--center",
        nargs=2,
        type=float,
        metavar=("X", "Y"),
        default=(0.0, 0.0),
        help="Image-space center for rotation/scale.",
    )
    parser.add_argument(
        "--normalize",
        action="store_true",
        help="Normalize output homography so H[2][2] is 1 when possible.",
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


def parse_matrix(value: object, label: str) -> Matrix3:
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError(f"{label} must be a 3x3 list")
    matrix: Matrix3 = []
    for row_idx, row in enumerate(value):
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError(f"{label}[{row_idx}] must contain 3 values")
        matrix.append([finite_float(cell, f"{label}[{row_idx}]") for cell in row])
    return matrix


def load_result(path: Path) -> dict[str, Any]:
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object")
    parse_matrix(data.get("homography_img_to_world"), "homography_img_to_world")
    return data


def matmul(a: Matrix3, b: Matrix3) -> Matrix3:
    return [
        [
            sum(a[row][idx] * b[idx][col] for idx in range(3))
            for col in range(3)
        ]
        for row in range(3)
    ]


def translation(tx: float, ty: float) -> Matrix3:
    return [
        [1.0, 0.0, tx],
        [0.0, 1.0, ty],
        [0.0, 0.0, 1.0],
    ]


def rotation_ccw(angle_deg: float) -> Matrix3:
    radians = math.radians(angle_deg)
    c = math.cos(radians)
    s = math.sin(radians)
    return [
        [c, -s, 0.0],
        [s, c, 0.0],
        [0.0, 0.0, 1.0],
    ]


def scale_matrix(scale: float) -> Matrix3:
    if abs(scale) < 1e-12:
        raise ValueError("image-scale must be nonzero")
    return [
        [scale, 0.0, 0.0],
        [0.0, scale, 0.0],
        [0.0, 0.0, 1.0],
    ]


def inverse_image_transform(
    dx: float,
    dy: float,
    clockwise_rotation_deg: float,
    image_scale: float,
    center_x: float,
    center_y: float,
) -> Matrix3:
    """Return transform from perturbed image coordinates to reference coordinates."""

    inverse_translate = translation(-dx, -dy)
    to_center = translation(-center_x, -center_y)
    from_center = translation(center_x, center_y)
    inverse_scale = scale_matrix(1.0 / image_scale)
    inverse_rotation = rotation_ccw(clockwise_rotation_deg)

    centered_inverse = matmul(from_center, matmul(inverse_rotation, matmul(inverse_scale, to_center)))
    return matmul(centered_inverse, inverse_translate)


def normalize_homography(matrix: Matrix3) -> Matrix3:
    denom = matrix[2][2]
    if abs(denom) < 1e-12:
        return matrix
    return [[cell / denom for cell in row] for row in matrix]


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    try:
        result = load_result(input_path)
        base_h = parse_matrix(result["homography_img_to_world"], "homography_img_to_world")
        dx, dy = args.image_translate
        center_x, center_y = args.center
        image_transform = inverse_image_transform(
            dx,
            dy,
            args.image_rotation_deg,
            args.image_scale,
            center_x,
            center_y,
        )
        perturbed_h = matmul(base_h, image_transform)
        if args.normalize:
            perturbed_h = normalize_homography(perturbed_h)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    output = dict(result)
    output["source_result"] = str(input_path)
    output["method"] = "synthetic_image_space_perturbation"
    output["homography_img_to_world"] = perturbed_h
    output["perturbation"] = {
        "label": args.label,
        "model": "image_space_inverse_composition",
        "image_translate_pixels": [float(dx), float(dy)],
        "image_rotation_clockwise_degrees": float(args.image_rotation_deg),
        "image_scale": float(args.image_scale),
        "center_pixels": [float(center_x), float(center_y)],
        "perturbed_to_reference_image_transform": image_transform,
        "notes": (
            "This is a controlled sensitivity fixture, not a substitute for real "
            "camera-motion ground truth."
        ),
    }
    output["provenance"] = build_provenance(
        __file__,
        inputs=[input_path],
        declared_outputs=[output_path],
        extra={
            "label": args.label,
            "image_translate": [float(dx), float(dy)],
            "image_rotation_degrees": args.image_rotation_deg,
            "image_scale": args.image_scale,
            "center": [float(center_x), float(center_y)],
            "normalize": args.normalize,
        },
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(output, f, indent=2)

    print(f"Wrote perturbed homography: {output_path}")
    print(f"Label: {args.label}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
