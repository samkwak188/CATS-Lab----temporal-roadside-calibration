#!/usr/bin/env python3
"""Extract frames from a video and write CSV and JSON manifests."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

from provenance import build_provenance, file_record


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract evenly spaced frames from a video using OpenCV."
    )
    parser.add_argument("--video", required=True, help="Path to input video.")
    parser.add_argument("--out-dir", required=True, help="Directory for extracted frames.")
    parser.add_argument(
        "--every-n-frames",
        type=int,
        default=30,
        help="Save one frame every N decoded frames.",
    )
    parser.add_argument("--start-frame", type=int, default=0, help="First frame index to consider.")
    parser.add_argument("--max-frames", type=int, default=0, help="Maximum frames to save; 0 means no limit.")
    parser.add_argument("--prefix", default="frame", help="Output frame filename prefix.")
    parser.add_argument("--ext", default="jpg", choices=["jpg", "png"], help="Output image extension.")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing manifest files and matching extracted frames in the output directory.",
    )
    return parser.parse_args()


def existing_outputs(out_dir: Path, prefix: str, ext: str) -> list[Path]:
    outputs = [out_dir / "manifest.csv", out_dir / "manifest.json"]
    outputs.extend(sorted(out_dir.glob(f"{prefix}_*.{ext}")))
    return [path for path in outputs if path.exists()]


def remove_existing_outputs(out_dir: Path, prefix: str, ext: str) -> None:
    for path in existing_outputs(out_dir, prefix, ext):
        if path.is_file():
            path.unlink()


def main() -> int:
    args = parse_args()

    if args.every_n_frames <= 0:
        print("--every-n-frames must be positive", file=sys.stderr)
        return 2
    if args.start_frame < 0:
        print("--start-frame must be non-negative", file=sys.stderr)
        return 2
    if args.max_frames < 0:
        print("--max-frames must be non-negative", file=sys.stderr)
        return 2

    try:
        import cv2
    except ImportError:
        print("OpenCV is required. Install with: python3 -m pip install opencv-python", file=sys.stderr)
        return 3

    video_path = Path(args.video)
    if not video_path.exists():
        print(f"Video not found: {video_path}", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stale_outputs = existing_outputs(out_dir, args.prefix, args.ext)
    if stale_outputs and not args.overwrite:
        preview = ", ".join(str(path) for path in stale_outputs[:5])
        suffix = " ..." if len(stale_outputs) > 5 else ""
        print(
            f"Output directory already contains extraction outputs: {preview}{suffix}. "
            "Use --overwrite to replace them.",
            file=sys.stderr,
        )
        return 2
    if stale_outputs:
        remove_existing_outputs(out_dir, args.prefix, args.ext)

    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        print(f"Could not open video: {video_path}", file=sys.stderr)
        return 4

    fps = capture.get(cv2.CAP_PROP_FPS) or 0.0
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    manifest_path = out_dir / "manifest.csv"
    manifest_json_path = out_dir / "manifest.json"

    saved = 0
    decoded_idx = 0
    frame_records: list[dict[str, object]] = []

    while True:
        ok, frame = capture.read()
        if not ok:
            break

        should_consider = decoded_idx >= args.start_frame
        should_save = should_consider and ((decoded_idx - args.start_frame) % args.every_n_frames == 0)

        if should_save:
            filename = f"{args.prefix}_{saved:06d}.{args.ext}"
            out_path = out_dir / filename
            if not cv2.imwrite(str(out_path), frame):
                capture.release()
                print(f"Failed to write frame: {out_path}", file=sys.stderr)
                return 5
            timestamp = decoded_idx / fps if fps > 0 else ""
            frame_records.append(
                {
                    "saved_index": saved,
                    "source_frame": decoded_idx,
                    "timestamp_sec": timestamp,
                    "path": str(out_path),
                }
            )
            saved += 1
            if args.max_frames and saved >= args.max_frames:
                break

        decoded_idx += 1

    capture.release()

    with manifest_path.open("w", newline="") as manifest_file:
        writer = csv.DictWriter(
            manifest_file,
            fieldnames=["saved_index", "source_frame", "timestamp_sec", "path"],
        )
        writer.writeheader()
        for record in frame_records:
            writer.writerow(record)

    frame_paths = [Path(record["path"]) for record in frame_records]
    frame_file_records = [file_record(path) for path in frame_paths]

    manifest_json = {
        "source_video": str(video_path),
        "output_dir": str(out_dir),
        "manifest_csv": str(manifest_path),
        "saved_frame_count": saved,
        "source_frame_count": frame_count,
        "source_fps": fps,
        "source_width": width,
        "source_height": height,
        "extraction": {
            "every_n_frames": args.every_n_frames,
            "start_frame": args.start_frame,
            "max_frames": args.max_frames,
            "prefix": args.prefix,
            "ext": args.ext,
            "overwrite": args.overwrite,
        },
        "frames": frame_records,
        "frame_files": frame_file_records,
        "provenance": build_provenance(
            __file__,
            inputs=[video_path],
            declared_outputs=[manifest_path, manifest_json_path, *frame_paths],
            extra={
                "saved_frame_count": saved,
                "source_frame_count": frame_count,
                "source_fps": fps,
                "source_width": width,
                "source_height": height,
            },
        ),
    }

    with manifest_json_path.open("w") as f:
        json.dump(manifest_json, f, indent=2)

    print(f"Saved {saved} frames to {out_dir}")
    print(f"Manifest: {manifest_path}")
    print(f"Manifest JSON: {manifest_json_path}")
    if frame_count:
        print(f"Source frame count: {frame_count}")
    if fps:
        print(f"Source FPS: {fps:.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
