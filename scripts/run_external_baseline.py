#!/usr/bin/env python3
"""Run or dry-run a first-wave external calibration baseline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

from provenance import build_provenance, file_record


METHODS = ["geocalib", "anycalib", "deep_vp"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run an external baseline on a frame manifest.")
    parser.add_argument("--method", required=True, choices=METHODS)
    parser.add_argument("--frame-manifest", required=True, help="Frame extraction manifest JSON.")
    parser.add_argument("--output-dir", required=True, help="Directory for external baseline outputs.")
    parser.add_argument("--output-json", required=True, help="Structured output JSON path.")
    parser.add_argument("--device", default="auto", help="auto, cpu, cuda, or a torch device string.")
    parser.add_argument("--camera-model", default="pinhole", help="Camera model for GeoCalib/AnyCalib.")
    parser.add_argument("--anycalib-model-id", default="anycalib_pinhole", help="AnyCalib model ID.")
    parser.add_argument("--shared-intrinsics", action="store_true", help="Use shared intrinsics for GeoCalib batches.")
    parser.add_argument("--repo-dir", default="", help="External repo directory, required for deep_vp.")
    parser.add_argument("--max-frames", type=int, default=0, help="Limit frames used; 0 means all frames.")
    parser.add_argument("--dry-run", action="store_true", help="Validate inputs and write a dry-run JSON only.")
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


def frame_paths_from_manifest(path: Path, max_frames: int = 0) -> list[Path]:
    manifest = load_json_object(path)
    frames = manifest.get("frames")
    if not isinstance(frames, list) or not frames:
        raise ValueError("frame manifest must contain a non-empty frames list")
    frame_paths: list[Path] = []
    for frame in frames:
        if not isinstance(frame, dict) or not isinstance(frame.get("path"), str):
            raise ValueError("each frame record must contain a path string")
        frame_path = Path(frame["path"])
        if not frame_path.exists():
            raise ValueError(f"frame path does not exist: {frame_path}")
        frame_paths.append(frame_path)
        if max_frames and len(frame_paths) >= max_frames:
            break
    return frame_paths


def write_frame_list(frame_paths: list[Path], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    frame_list = output_dir / "frame_list.txt"
    frame_list.write_text("\n".join(str(path) for path in frame_paths) + "\n")
    return frame_list


def resolve_torch_device(torch_module: Any, requested: str) -> str:
    if requested == "auto":
        return "cuda" if torch_module.cuda.is_available() else "cpu"
    return requested


def to_serializable(value: Any) -> Any:
    if hasattr(value, "detach"):
        return value.detach().cpu().tolist()
    if hasattr(value, "cpu") and hasattr(value, "tolist"):
        return value.cpu().tolist()
    if hasattr(value, "tolist"):
        return value.tolist()
    if isinstance(value, dict):
        return {str(key): to_serializable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_serializable(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)


def run_geocalib(args: argparse.Namespace, frame_paths: list[Path]) -> dict[str, Any]:
    try:
        import torch
        from geocalib import GeoCalib
    except ImportError as exc:
        raise RuntimeError(f"GeoCalib dependencies are not installed: {exc}") from exc

    device = resolve_torch_device(torch, args.device)
    model = GeoCalib().to(device)
    images = [model.load_image(str(path)).to(device) for path in frame_paths]
    if len(images) == 1:
        result = model.calibrate(images[0], camera_model=args.camera_model)
    else:
        result = model.calibrate(
            images,
            camera_model=args.camera_model,
            shared_intrinsics=args.shared_intrinsics,
        )
    return {
        "device": device,
        "camera_model": args.camera_model,
        "shared_intrinsics": args.shared_intrinsics,
        "result": to_serializable(result),
    }


def run_anycalib(args: argparse.Namespace, frame_paths: list[Path]) -> dict[str, Any]:
    try:
        import numpy as np
        import torch
        from PIL import Image
        from anycalib import AnyCalib
    except ImportError as exc:
        raise RuntimeError(f"AnyCalib dependencies are not installed: {exc}") from exc

    device = resolve_torch_device(torch, args.device)
    model = AnyCalib(model_id=args.anycalib_model_id).to(device)
    outputs = []
    for frame_path in frame_paths:
        image = np.array(Image.open(frame_path).convert("RGB"))
        tensor = torch.tensor(image, dtype=torch.float32, device=device).permute(2, 0, 1) / 255.0
        outputs.append(
            {
                "frame": str(frame_path),
                "output": to_serializable(model.predict(tensor, cam_id=args.camera_model)),
            }
        )
    return {
        "device": device,
        "camera_model": args.camera_model,
        "model_id": args.anycalib_model_id,
        "result": outputs,
    }


def common_frame_parent(frame_paths: list[Path]) -> Path:
    parents = {path.parent for path in frame_paths}
    if len(parents) != 1:
        raise ValueError("deep_vp preview expects all frame paths to live in one folder")
    return next(iter(parents))


def run_deep_vp(args: argparse.Namespace, frame_paths: list[Path], output_dir: Path) -> dict[str, Any]:
    if not args.repo_dir:
        raise ValueError("--repo-dir is required for deep_vp")
    repo_dir = Path(args.repo_dir)
    preview = repo_dir / "preview_heatmap.py"
    if not preview.exists():
        raise ValueError(f"deep_vp preview script not found: {preview}")

    input_dir = common_frame_parent(frame_paths)
    stdout_path = output_dir / "deep_vp_preview_stdout.txt"
    stderr_path = output_dir / "deep_vp_preview_stderr.txt"
    command = [
        sys.executable,
        str(preview),
        "-b",
        "32",
        "-ps",
        "25.0",
        "-cd",
        "10",
        "-exp",
        "1",
        "-r",
        "75",
        str(input_dir),
    ]
    result = subprocess.run(command, cwd=repo_dir, capture_output=True, text=True)
    stdout_path.write_text(result.stdout)
    stderr_path.write_text(result.stderr)
    return {
        "command": command,
        "returncode": result.returncode,
        "input_dir": str(input_dir),
        "stdout": str(stdout_path),
        "stderr": str(stderr_path),
    }


def write_output(
    args: argparse.Namespace,
    frame_paths: list[Path],
    frame_list: Path,
    output_payload: dict[str, Any],
    exit_code: int,
) -> None:
    output_path = Path(args.output_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "method": args.method,
        "dry_run": args.dry_run,
        "exit_code": exit_code,
        "frame_manifest": args.frame_manifest,
        "frame_count": len(frame_paths),
        "frame_list": str(frame_list),
        "frames": [file_record(path) for path in frame_paths],
        "output": output_payload,
        "provenance": build_provenance(
            __file__,
            inputs=[args.frame_manifest, *frame_paths],
            declared_outputs=[output_path, frame_list],
            extra={
                "method": args.method,
                "dry_run": args.dry_run,
                "camera_model": args.camera_model,
                "anycalib_model_id": args.anycalib_model_id,
                "shared_intrinsics": args.shared_intrinsics,
            },
        ),
    }
    with output_path.open("w") as f:
        json.dump(payload, f, indent=2)


def main() -> int:
    args = parse_args()
    output_dir = Path(args.output_dir)

    try:
        frame_paths = frame_paths_from_manifest(Path(args.frame_manifest), args.max_frames)
        frame_list = write_frame_list(frame_paths, output_dir)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.dry_run:
        write_output(
            args,
            frame_paths,
            frame_list,
            {
                "status": "dry_run_only",
                "message": "Inputs and output paths are valid; external baseline was not executed.",
            },
            0,
        )
        print(f"Dry-run output written: {args.output_json}")
        return 0

    try:
        if args.method == "geocalib":
            output = run_geocalib(args, frame_paths)
        elif args.method == "anycalib":
            output = run_anycalib(args, frame_paths)
        else:
            output = run_deep_vp(args, frame_paths, output_dir)
    except (RuntimeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 3

    write_output(args, frame_paths, frame_list, output, 0)
    print(f"Output written: {args.output_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
