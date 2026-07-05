#!/usr/bin/env python3
"""Validate a homography point-correspondence JSON file before calibration."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Iterable


Point = tuple[float, float]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate homography point annotations.")
    parser.add_argument("--points", required=True, help="JSON file with image_points and world_points.")
    parser.add_argument(
        "--require-image",
        action="store_true",
        help="Treat a missing input_image path as an error instead of a warning.",
    )
    parser.add_argument(
        "--min-area",
        type=float,
        default=1e-6,
        help="Minimum convex-hull area for image and world point sets.",
    )
    return parser.parse_args()


def as_points(value: object, name: str) -> list[Point]:
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a list")
    points: list[Point] = []
    for idx, item in enumerate(value):
        if not isinstance(item, list) or len(item) != 2:
            raise ValueError(f"{name}[{idx}] must be a 2-element list")
        try:
            x = float(item[0])
            y = float(item[1])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{name}[{idx}] must contain numeric values") from exc
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError(f"{name}[{idx}] must contain finite numeric values")
        points.append((x, y))
    return points


def cross(origin: Point, a: Point, b: Point) -> float:
    return (a[0] - origin[0]) * (b[1] - origin[1]) - (a[1] - origin[1]) * (b[0] - origin[0])


def convex_hull(points: Iterable[Point]) -> list[Point]:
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


def duplicate_count(points: list[Point]) -> int:
    return len(points) - len(set(points))


def main() -> int:
    args = parse_args()
    path = Path(args.points)

    errors: list[str] = []
    warnings: list[str] = []

    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: could not read {path}: {exc}", file=sys.stderr)
        return 2

    try:
        image_points = as_points(data.get("image_points"), "image_points")
        world_points = as_points(data.get("world_points"), "world_points")
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if len(image_points) != len(world_points):
        errors.append("image_points and world_points must have the same length")
    if len(image_points) < 4:
        errors.append("at least 4 point pairs are required")

    for name, points in (("image_points", image_points), ("world_points", world_points)):
        duplicates = duplicate_count(points)
        if duplicates:
            errors.append(f"{name} contains {duplicates} duplicate point(s)")
        hull = convex_hull(points)
        area = polygon_area(hull)
        if area <= args.min_area:
            errors.append(f"{name} appears collinear or degenerate; convex hull area={area:.6g}")

    input_image = data.get("input_image")
    if input_image:
        image_path = Path(input_image)
        if not image_path.exists():
            message = f"input_image does not exist: {input_image}"
            if args.require_image:
                errors.append(message)
            else:
                warnings.append(message)
    elif args.require_image:
        errors.append("input_image is required but missing")

    warp_size = data.get("warp_size")
    if warp_size is not None:
        if (
            not isinstance(warp_size, list)
            or len(warp_size) != 2
            or not all(isinstance(v, (int, float)) and v > 0 for v in warp_size)
        ):
            errors.append("warp_size must be a 2-element positive numeric list")

    if warnings:
        for warning in warnings:
            print(f"WARNING: {warning}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    image_area = polygon_area(convex_hull(image_points))
    world_area = polygon_area(convex_hull(world_points))
    print(f"OK: {len(image_points)} point pairs")
    print(f"Image convex hull area: {image_area:.6f}")
    print(f"World convex hull area: {world_area:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

