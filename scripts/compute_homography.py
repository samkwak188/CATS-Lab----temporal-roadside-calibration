#!/usr/bin/env python3
"""Compute a planar homography from image/world point correspondences."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compute image-to-ground homography and reprojection error."
    )
    parser.add_argument("--points", required=True, help="JSON file with image_points and world_points.")
    parser.add_argument("--output", required=True, help="Output JSON file for homography and metrics.")
    parser.add_argument(
        "--method",
        default="ransac",
        choices=["0", "ransac", "lmeds", "rho"],
        help="OpenCV findHomography method.",
    )
    parser.add_argument("--ransac-threshold", type=float, default=3.0, help="RANSAC reprojection threshold.")
    return parser.parse_args()


def load_points(path: Path) -> dict[str, Any]:
    with path.open("r") as f:
        data = json.load(f)
    if "image_points" not in data or "world_points" not in data:
        raise ValueError("JSON must contain image_points and world_points")
    if len(data["image_points"]) != len(data["world_points"]):
        raise ValueError("image_points and world_points must have the same length")
    if len(data["image_points"]) < 4:
        raise ValueError("At least 4 point pairs are required")
    return data


def method_flag(method: str, cv2: Any) -> int:
    return {
        "0": 0,
        "ransac": cv2.RANSAC,
        "lmeds": cv2.LMEDS,
        "rho": cv2.RHO,
    }[method]


def main() -> int:
    args = parse_args()

    try:
        import cv2
        import numpy as np
    except ImportError:
        print("OpenCV and NumPy are required. Install with: python3 -m pip install opencv-python numpy", file=sys.stderr)
        return 3

    points_path = Path(args.points)
    output_path = Path(args.output)

    try:
        data = load_points(points_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Could not load points: {exc}", file=sys.stderr)
        return 2

    image_points = np.asarray(data["image_points"], dtype=np.float64)
    world_points = np.asarray(data["world_points"], dtype=np.float64)

    homography, mask = cv2.findHomography(
        image_points,
        world_points,
        method_flag(args.method, cv2),
        ransacReprojThreshold=args.ransac_threshold,
    )

    if homography is None:
        print("Homography estimation failed", file=sys.stderr)
        return 4

    projected = cv2.perspectiveTransform(image_points.reshape(-1, 1, 2), homography).reshape(-1, 2)
    errors = np.linalg.norm(projected - world_points, axis=1)
    inlier_mask = mask.reshape(-1).astype(bool).tolist() if mask is not None else [True] * len(errors)

    result = {
        "source_points": str(points_path),
        "method": args.method,
        "ransac_threshold": args.ransac_threshold,
        "homography_img_to_world": homography.tolist(),
        "num_points": int(len(errors)),
        "num_inliers": int(sum(inlier_mask)),
        "mean_reprojection_error_world_units": float(errors.mean()),
        "max_reprojection_error_world_units": float(errors.max()),
        "per_point_errors": errors.tolist(),
        "inlier_mask": inlier_mask,
    }

    input_image = data.get("input_image")
    warp_output = data.get("warp_output")
    warp_size = data.get("warp_size")
    if input_image and warp_output and warp_size:
        image = cv2.imread(str(input_image))
        if image is None:
            result["warp_warning"] = f"Could not read input_image: {input_image}"
        else:
            width, height = int(warp_size[0]), int(warp_size[1])
            warped = cv2.warpPerspective(image, homography, (width, height))
            warp_path = Path(warp_output)
            warp_path.parent.mkdir(parents=True, exist_ok=True)
            if cv2.imwrite(str(warp_path), warped):
                result["warp_output"] = str(warp_path)
            else:
                result["warp_warning"] = f"Could not write warp_output: {warp_path}"

    provenance_inputs = [points_path]
    if input_image:
        provenance_inputs.append(Path(input_image))
    provenance_outputs = [output_path]
    if warp_output:
        provenance_outputs.append(Path(warp_output))
    result["provenance"] = build_provenance(
        __file__,
        inputs=provenance_inputs,
        declared_outputs=provenance_outputs,
        extra={
            "method": args.method,
            "ransac_threshold": args.ransac_threshold,
        },
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote homography result: {output_path}")
    print(f"Mean reprojection error: {result['mean_reprojection_error_world_units']:.6f}")
    print(f"Inliers: {result['num_inliers']}/{result['num_points']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
