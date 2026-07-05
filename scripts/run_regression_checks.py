#!/usr/bin/env python3
"""Run focused regression checks for local calibration research utilities."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
TMP = Path("/private/tmp/cats_regression")


def run(command: list[str], expected: int = 0) -> None:
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != expected:
        print(f"FAILED: {' '.join(command)}", file=sys.stderr)
        print(f"Expected exit {expected}, got {result.returncode}", file=sys.stderr)
        if result.stdout:
            print("STDOUT:", result.stdout, file=sys.stderr)
        if result.stderr:
            print("STDERR:", result.stderr, file=sys.stderr)
        raise SystemExit(1)


def load_json(path: Path) -> dict:
    with path.open("r") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise AssertionError(f"{path} is not a JSON object")
    return data


def assert_condition(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_validator() -> None:
    run(
        [
            sys.executable,
            "scripts/validate_homography_points.py",
            "--points",
            "data/annotations/homography_points.template.json",
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/validate_homography_points.py",
            "--points",
            "data/annotations/homography_points.degenerate.example.json",
        ],
        expected=1,
    )


def check_scene_card_validator() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    storage_path = TMP / "strict_scene_source.bin"
    storage_path.write_bytes(b"strict scene bytes\n")
    checksum = f"sha256:{sha256_file(storage_path)}"
    strict_card = TMP / "strict_scene_card.json"
    strict_card.write_text(
        json.dumps(
            {
                "scene_id": "strict_scene",
                "owner_source": "local regression fixture",
                "access_status": "local_test",
                "license_terms": "internal_regression_only",
                "receipt_date": "2026-07-05",
                "storage_path": str(storage_path),
                "checksum": checksum,
                "privacy_status": "synthetic_no_people",
                "redistribution_allowed": False,
                "camera_type": "fixed roadside camera",
                "resolution": "64x48",
                "fps": 10.0,
                "duration": 1.2,
                "fixed_ptz_unknown": "fixed",
                "lens_type": "pinhole",
                "weather_lighting": "synthetic",
                "road_type": "synthetic",
                "known_distances": "not_available",
                "calibration_files": "not_available",
                "map_satellite_available": "not_available",
                "lidar_radar_gps_available": "not_available",
                "ground_truth_speed": "not_available",
                "ground_truth_tracks": "not_available",
                "known_av_labels": "not_available",
                "allowed_outputs": "local_test_outputs",
                "notes": "Strict validator regression fixture.",
            },
            indent=2,
        )
    )
    mismatch_card = TMP / "strict_scene_card_bad_checksum.json"
    mismatch = load_json(strict_card)
    mismatch["checksum"] = "sha256:" + "0" * 64
    mismatch_card.write_text(json.dumps(mismatch, indent=2))

    run(
        [
            sys.executable,
            "scripts/validate_scene_card.py",
            "--card",
            "data/scenes/scene_card.template.json",
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/validate_scene_card.py",
            "--card",
            "data/scenes/scene_card.invalid.example.json",
        ],
        expected=1,
    )
    run(
        [
            sys.executable,
            "scripts/validate_scene_card.py",
            "--card",
            str(strict_card),
            "--require-storage",
            "--strict",
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/validate_scene_card.py",
            "--card",
            str(mismatch_card),
            "--require-storage",
            "--strict",
        ],
        expected=1,
    )


def check_repo_attempt_validator() -> None:
    run(
        [
            sys.executable,
            "scripts/validate_repo_attempt_note.py",
            "--note",
            "data/repo_attempts/repo_attempt.valid.example.md",
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/validate_repo_attempt_note.py",
            "--note",
            "data/repo_attempts/repo_attempt.invalid.example.md",
        ],
        expected=1,
    )


def check_visual_review_validator() -> None:
    run(
        [
            sys.executable,
            "scripts/validate_visual_review_note.py",
            "--note",
            "data/visual_reviews/visual_review.valid.example.md",
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/validate_visual_review_note.py",
            "--note",
            "data/visual_reviews/visual_review.valid.example.md",
            "--require-artifacts",
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/validate_visual_review_note.py",
            "--note",
            "data/visual_reviews/visual_review.invalid.example.md",
        ],
        expected=1,
    )


def check_access_review_validator() -> None:
    run(
        [
            sys.executable,
            "scripts/validate_access_review_note.py",
            "--note",
            "data/access_reviews/access_review.valid.example.md",
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/validate_access_review_note.py",
            "--note",
            "data/access_reviews/access_review.valid.example.md",
            "--require-approved",
        ],
        expected=1,
    )
    run(
        [
            sys.executable,
            "scripts/validate_access_review_note.py",
            "--note",
            "data/access_reviews/access_review.invalid.example.md",
        ],
        expected=1,
    )
    run(
        [
            sys.executable,
            "scripts/validate_access_review_note.py",
            "--note",
            "research/results/roundabouthd_access_review_20260705.md",
        ],
        expected=0,
    )


def write_approved_access_review(path: Path, fixture_dir: Path) -> None:
    path.write_text(
        "\n".join(
            [
                "# Public Data Access Review: Bundle Fixture",
                "",
                "Date: 2026-07-05",
                "Reviewer role: Dataset steward",
                "Candidate ID: bundle_fixture",
                "Candidate name: Bundle Fixture",
                "Primary source URL: internal_lab_source",
                "Access URL: internal_lab_source",
                "Dataset DOI: not_applicable",
                "Claim level: 2",
                "Claim wording: Synthetic fixture access is approved for local regression bundle validation only.",
                "Forbidden wording: public release authorized",
                "",
                "## Source Evidence",
                "",
                "Candidate registry path: data/public_samples/public_sample_candidates.json",
                "Intake decision path: research/results/public_sample_intake_decision_20260705.md",
                "Official repository URL: internal_lab_source",
                "Archive record URL: internal_lab_source",
                "Paper URL: internal_lab_source",
                "Dataset version: local_regression_fixture",
                "Dataset size: small synthetic files",
                "",
                "## License and Access",
                "",
                "Access route: local synthetic regression fixture",
                "License label: internal_regression_only",
                "License evidence URL: internal_lab_source",
                "License applies to: synthetic local files only",
                "Required citation: cite local regression fixture only in test logs",
                "Redistribution status: approved_for_local_regression_only",
                "Derived output status: approved_for_local_regression_only",
                "Screenshot sharing status: approved_for_local_regression_only",
                "Contact or approval needed: already approved by regression fixture owner",
                "",
                "## Privacy and Storage",
                "",
                "Public road video status: synthetic no public road imagery",
                "Personal data risk: low",
                "Privacy review status: approved",
                "Storage plan: local temporary regression directory",
                f"Allowed local path: {fixture_dir}",
                "Retention or deletion plan: temporary regression files may be deleted after test",
                "",
                "## Ingestion Readiness",
                "",
                "Download allowed now: yes",
                "Scene card allowed now: yes",
                "Frame extraction allowed now: yes",
                "Public display allowed now: no",
                "Maximum claim before scene card: synthetic access approval only",
                "",
                "## Decision",
                "",
                "Approve / conditional / reject: approve",
                "Blocking issues: none",
                "Required follow-up: use only for local regression",
                "Reviewer signoff: dataset_steward_fixture",
                "",
            ]
        )
    )


def check_access_approval_request_builder() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "access_approval_request"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    roundabout_json = fixture_dir / "roundabouthd_approval_request.json"
    roundabout_md = fixture_dir / "roundabouthd_approval_request.md"
    run(
        [
            sys.executable,
            "scripts/build_access_approval_request.py",
            "--access-review",
            "research/results/roundabouthd_access_review_20260705.md",
            "--candidate-scores",
            "research/results/public_sample_intake_scores_20260705.json",
            "--output-json",
            str(roundabout_json),
            "--output-md",
            str(roundabout_md),
            "--date",
            "2026-07-05",
        ]
    )
    roundabout = load_json(roundabout_json)
    assert_condition(roundabout["approval_status"] == "needs_decision", "RoundaboutHD should need decisions")
    assert_condition(roundabout["candidate"]["id"] == "roundabouthd", "approval request candidate mismatch")
    assert_condition(len(roundabout["approval_decisions"]) >= 8, "approval request should include decision items")
    assert_condition("license scope" in roundabout["blocking_issues"], "approval request missing blocker")
    assert_condition("provenance" in roundabout, "approval request missing provenance")
    assert_condition("Access Approval Request" in roundabout_md.read_text(), "approval request markdown missing title")

    approved_review = fixture_dir / "approved_access_review.md"
    write_approved_access_review(approved_review, fixture_dir)
    approved_json = fixture_dir / "approved_request.json"
    run(
        [
            sys.executable,
            "scripts/build_access_approval_request.py",
            "--access-review",
            str(approved_review),
            "--output-json",
            str(approved_json),
            "--date",
            "2026-07-05",
        ]
    )
    approved = load_json(approved_json)
    assert_condition(
        approved["approval_status"] == "approved_for_ingestion",
        "approved access review should produce approved request status",
    )


def check_scene_card_from_access_review_builder() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "scene_card_from_access_review"
    fixture_dir.mkdir(parents=True, exist_ok=True)
    source_file = fixture_dir / "approved_source.mp4"
    source_file.write_bytes(b"approved source bytes\n")

    approved_review = fixture_dir / "approved_access_review.md"
    write_approved_access_review(approved_review, fixture_dir)

    scene_card = fixture_dir / "generated_scene_card.json"
    plan_json = fixture_dir / "generated_scene_card_plan.json"
    plan_md = fixture_dir / "generated_scene_card_plan.md"
    run(
        [
            sys.executable,
            "scripts/build_scene_card_from_access_review.py",
            "--access-review",
            str(approved_review),
            "--scene-id",
            "generated_scene_fixture",
            "--storage-path",
            str(source_file),
            "--resolution",
            "64x48",
            "--fps",
            "10.0",
            "--duration",
            "1.0",
            "--road-type",
            "synthetic_regression_road",
            "--ground-truth-tracks",
            "synthetic_local_fixture_tracks",
            "--output-card",
            str(scene_card),
            "--output-plan-json",
            str(plan_json),
            "--output-plan-md",
            str(plan_md),
            "--date",
            "2026-07-05",
        ]
    )
    card = load_json(scene_card)
    assert_condition(card["scene_id"] == "generated_scene_fixture", "generated scene id mismatch")
    assert_condition(card["checksum"] == f"sha256:{sha256_file(source_file)}", "generated checksum mismatch")
    assert_condition(card["access_status"] == "approved_access_review", "generated access status mismatch")
    plan = load_json(plan_json)
    assert_condition(plan["registration_status"] == "strict_ready_candidate", "generated plan should be strict-ready")
    assert_condition("provenance" in plan, "generated scene-card plan missing provenance")
    assert_condition("Scene Card Registration Plan" in plan_md.read_text(), "generated plan markdown missing title")
    run(
        [
            sys.executable,
            "scripts/validate_scene_card.py",
            "--card",
            str(scene_card),
            "--require-storage",
            "--strict",
        ],
        expected=0,
    )

    draft_card = fixture_dir / "generated_draft_scene_card.json"
    draft_plan = fixture_dir / "generated_draft_scene_card_plan.json"
    run(
        [
            sys.executable,
            "scripts/build_scene_card_from_access_review.py",
            "--access-review",
            str(approved_review),
            "--scene-id",
            "generated_draft_scene_fixture",
            "--output-card",
            str(draft_card),
            "--output-plan-json",
            str(draft_plan),
            "--date",
            "2026-07-05",
        ]
    )
    draft = load_json(draft_plan)
    assert_condition(draft["registration_status"] == "draft_pending_storage", "draft should wait for storage")
    run(
        [
            sys.executable,
            "scripts/validate_scene_card.py",
            "--card",
            str(draft_card),
        ],
        expected=0,
    )
    run(
        [
            sys.executable,
            "scripts/build_scene_card_from_access_review.py",
            "--access-review",
            "research/results/roundabouthd_access_review_20260705.md",
            "--scene-id",
            "blocked_roundabouthd_scene",
            "--output-card",
            str(fixture_dir / "blocked_roundabouthd_scene_card.json"),
        ],
        expected=1,
    )


def check_post_approval_scene_workflow_planner() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "post_approval_scene_workflow"
    fixture_dir.mkdir(parents=True, exist_ok=True)
    source_file = fixture_dir / "approved_source.mp4"
    source_file.write_bytes(b"approved workflow source bytes\n")

    approved_review = fixture_dir / "approved_access_review.md"
    write_approved_access_review(approved_review, fixture_dir)

    plan_json = fixture_dir / "workflow_plan.json"
    plan_md = fixture_dir / "workflow_plan.md"
    run(
        [
            sys.executable,
            "scripts/plan_post_approval_scene_workflow.py",
            "--access-review",
            str(approved_review),
            "--scene-id",
            "post_approval_fixture_scene",
            "--storage-path",
            str(source_file),
            "--output-json",
            str(plan_json),
            "--output-md",
            str(plan_md),
            "--date",
            "2026-07-05",
        ]
    )
    plan = load_json(plan_json)
    expected_steps = [
        "01_validate_access_review",
        "02_generate_scene_card",
        "03_validate_scene_card_strict",
        "04_extract_frames",
        "05_build_readiness_report",
        "06_build_handoff_packet",
        "07_validate_scene_intake_bundle",
        "08_record_execution_manifest",
    ]
    assert_condition(plan["workflow_status"] == "ready_to_execute", "approved workflow should be ready")
    assert_condition([step["step_id"] for step in plan["commands"]] == expected_steps, "workflow step order changed")
    assert_condition(all(step["enabled"] for step in plan["commands"]), "approved workflow commands should be enabled")
    assert_condition("provenance" in plan, "workflow plan missing provenance")
    assert_condition(
        "Post-Approval Scene Workflow Plan" in plan_md.read_text(),
        "workflow markdown missing title",
    )

    blocked_json = fixture_dir / "blocked_roundabouthd_workflow_plan.json"
    run(
        [
            sys.executable,
            "scripts/plan_post_approval_scene_workflow.py",
            "--access-review",
            "research/results/roundabouthd_access_review_20260705.md",
            "--scene-id",
            "blocked_roundabouthd_scene",
            "--storage-path",
            str(source_file),
            "--output-json",
            str(blocked_json),
            "--date",
            "2026-07-05",
        ],
        expected=1,
    )
    blocked = load_json(blocked_json)
    assert_condition(
        blocked["workflow_status"] == "blocked_access_review",
        "conditional access review should block workflow planner",
    )
    assert_condition(
        blocked["commands"][0]["enabled"] and not any(step["enabled"] for step in blocked["commands"][1:]),
        "blocked workflow should enable only the access validator step",
    )


def check_scene_intake_bundle_validator() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "scene_intake_bundle_fixture"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    source_path = fixture_dir / "source_video.bin"
    source_path.write_bytes(b"scene intake bundle source bytes\n")
    scene_card = fixture_dir / "scene_card.json"
    scene_card.write_text(
        json.dumps(
            {
                "scene_id": "bundle_fixture_scene",
                "owner_source": "local regression fixture",
                "access_status": "approved_access_review",
                "license_terms": "internal_regression_only",
                "receipt_date": "2026-07-05",
                "storage_path": str(source_path),
                "checksum": f"sha256:{sha256_file(source_path)}",
                "privacy_status": "synthetic_no_people",
                "redistribution_allowed": False,
                "camera_type": "fixed roadside camera",
                "resolution": "64x48",
                "fps": 10.0,
                "duration": 1.0,
                "fixed_ptz_unknown": "fixed",
                "lens_type": "pinhole",
                "weather_lighting": "synthetic",
                "road_type": "synthetic",
                "known_distances": "not_available",
                "calibration_files": "not_available",
                "map_satellite_available": "not_available",
                "lidar_radar_gps_available": "not_available",
                "ground_truth_speed": "not_available",
                "ground_truth_tracks": "not_available",
                "known_av_labels": "not_available",
                "allowed_outputs": "local_regression_outputs_only",
                "notes": "Scene intake bundle regression fixture.",
            },
            indent=2,
        )
    )

    frames_dir = fixture_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_paths = []
    for idx in range(2):
        frame_path = frames_dir / f"frame_{idx:06d}.jpg"
        frame_path.write_bytes(f"bundle frame {idx}\n".encode("ascii"))
        frame_paths.append(frame_path)
    frame_manifest = frames_dir / "manifest.json"
    frame_manifest.write_text(
        json.dumps(
            {
                "source_video": str(source_path),
                "output_dir": str(frames_dir),
                "manifest_csv": str(frames_dir / "manifest.csv"),
                "saved_frame_count": len(frame_paths),
                "source_frame_count": len(frame_paths),
                "source_fps": 10.0,
                "source_width": 64,
                "source_height": 48,
                "frames": [
                    {
                        "saved_index": idx,
                        "source_frame": idx,
                        "timestamp_sec": idx / 10.0,
                        "path": str(frame_path),
                    }
                    for idx, frame_path in enumerate(frame_paths)
                ],
                "frame_files": [
                    {
                        "path": str(frame_path),
                        "exists": True,
                        "size_bytes": frame_path.stat().st_size,
                        "sha256": sha256_file(frame_path),
                    }
                    for frame_path in frame_paths
                ],
                "provenance": {
                    "created_utc": "2026-07-05T00:00:00+00:00",
                    "inputs": [{"path": str(source_path), "sha256": sha256_file(source_path)}],
                },
            },
            indent=2,
        )
    )

    access_review = fixture_dir / "approved_access_review.md"
    write_approved_access_review(access_review, fixture_dir)

    readiness_json = fixture_dir / "readiness_report.json"
    readiness_md = fixture_dir / "readiness_report.md"
    run(
        [
            sys.executable,
            "scripts/build_scene_readiness_report.py",
            "--scene-card",
            str(scene_card),
            "--frame-manifest",
            str(frame_manifest),
            "--output-json",
            str(readiness_json),
            "--output-md",
            str(readiness_md),
            "--date",
            "2026-07-05",
        ]
    )

    handoff_json = fixture_dir / "handoff_packet.json"
    handoff_md = fixture_dir / "handoff_packet.md"
    run(
        [
            sys.executable,
            "scripts/build_handoff_packet.py",
            "--scene-id",
            "bundle_fixture_scene",
            "--scene-card",
            str(scene_card),
            "--frame-manifest",
            str(frame_manifest),
            "--readiness-report",
            str(readiness_json),
            "--output-json",
            str(handoff_json),
            "--output-md",
            str(handoff_md),
            "--date",
            "2026-07-05",
        ]
    )

    bundle_json = fixture_dir / "bundle_report.json"
    bundle_md = fixture_dir / "bundle_report.md"
    run(
        [
            sys.executable,
            "scripts/validate_scene_intake_bundle.py",
            "--scene-id",
            "bundle_fixture_scene",
            "--access-review",
            str(access_review),
            "--scene-card",
            str(scene_card),
            "--frame-manifest",
            str(frame_manifest),
            "--readiness-report",
            str(readiness_json),
            "--handoff-packet",
            str(handoff_json),
            "--require-handoff",
            "--output-json",
            str(bundle_json),
            "--output-md",
            str(bundle_md),
            "--date",
            "2026-07-05",
        ]
    )
    bundle = load_json(bundle_json)
    assert_condition(bundle["bundle_status"] == "ready_for_mentor_review", "bundle should be ready")
    assert_condition(all(check["passed"] for check in bundle["checks"]), "all bundle checks should pass")
    assert_condition("provenance" in bundle, "bundle report missing provenance")
    assert_condition("Scene Intake Bundle Validation" in bundle_md.read_text(), "bundle markdown missing title")

    blocked_json = fixture_dir / "blocked_bundle_report.json"
    run(
        [
            sys.executable,
            "scripts/validate_scene_intake_bundle.py",
            "--scene-id",
            "bundle_fixture_scene",
            "--access-review",
            "research/results/roundabouthd_access_review_20260705.md",
            "--scene-card",
            str(scene_card),
            "--frame-manifest",
            str(frame_manifest),
            "--readiness-report",
            str(readiness_json),
            "--output-json",
            str(blocked_json),
        ],
        expected=1,
    )
    blocked = load_json(blocked_json)
    assert_condition(blocked["bundle_status"] == "blocked", "conditional access review should block bundle")


def check_external_baseline_planner() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "external_baseline_fixture"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    storage_path = fixture_dir / "source_video_placeholder.bin"
    storage_path.write_bytes(b"external baseline source bytes\n")
    scene_card = fixture_dir / "scene_card.json"
    scene_card.write_text(
        json.dumps(
            {
                "scene_id": "external_fixture_scene",
                "owner_source": "local regression fixture",
                "access_status": "local_test",
                "license_terms": "internal_regression_only",
                "receipt_date": "2026-07-05",
                "storage_path": str(storage_path),
                "checksum": f"sha256:{sha256_file(storage_path)}",
                "privacy_status": "synthetic_no_people",
                "redistribution_allowed": False,
                "camera_type": "fixed roadside camera",
                "resolution": "64x48",
                "fps": 10.0,
                "duration": 1.0,
                "fixed_ptz_unknown": "fixed",
                "lens_type": "pinhole",
                "weather_lighting": "synthetic",
                "road_type": "synthetic",
                "known_distances": "not_available",
                "calibration_files": "not_available",
                "map_satellite_available": "not_available",
                "lidar_radar_gps_available": "not_available",
                "ground_truth_speed": "not_available",
                "ground_truth_tracks": "not_available",
                "known_av_labels": "not_available",
                "allowed_outputs": "local_test_outputs",
                "notes": "External baseline planner regression fixture.",
            },
            indent=2,
        )
    )

    frames_dir = fixture_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_paths = []
    for idx in range(2):
        frame_path = frames_dir / f"frame_{idx:06d}.jpg"
        frame_path.write_bytes(f"synthetic frame {idx}\n".encode("ascii"))
        frame_paths.append(frame_path)
    frame_manifest = frames_dir / "manifest.json"
    frame_manifest.write_text(
        json.dumps(
            {
                "source_video": str(storage_path),
                "output_dir": str(frames_dir),
                "manifest_csv": str(frames_dir / "manifest.csv"),
                "saved_frame_count": len(frame_paths),
                "source_frame_count": len(frame_paths),
                "source_fps": 10.0,
                "source_width": 64,
                "source_height": 48,
                "frames": [
                    {
                        "saved_index": idx,
                        "source_frame": idx,
                        "timestamp_sec": idx / 10.0,
                        "path": str(frame_path),
                    }
                    for idx, frame_path in enumerate(frame_paths)
                ],
                "frame_files": [
                    {
                        "path": str(frame_path),
                        "exists": True,
                        "size_bytes": frame_path.stat().st_size,
                        "sha256": sha256_file(frame_path),
                    }
                    for frame_path in frame_paths
                ],
            },
            indent=2,
        )
    )

    for method in ["geocalib", "anycalib", "deep_vp"]:
        plan_json = fixture_dir / f"{method}_plan.json"
        plan_md = fixture_dir / f"{method}_plan.md"
        output_dir = fixture_dir / "outputs" / method
        run(
            [
                sys.executable,
                "scripts/plan_external_baseline_run.py",
                "--method",
                method,
                "--scene-card",
                str(scene_card),
                "--frame-manifest",
                str(frame_manifest),
                "--plan-json",
                str(plan_json),
                "--plan-md",
                str(plan_md),
                "--output-dir",
                str(output_dir),
                "--date",
                "2026-07-05",
            ]
        )
        plan = load_json(plan_json)
        assert_condition(plan["method"]["id"] == method, f"unexpected method in {method} plan")
        assert_condition(plan["frames"]["count"] == 2, f"unexpected frame count in {method} plan")
        assert_condition("provenance" in plan, f"{method} plan missing provenance")
        assert_condition((output_dir / "frame_list.txt").exists(), f"{method} frame list missing")
        assert_condition("External Baseline Run Plan" in plan_md.read_text(), f"{method} markdown missing title")

    dry_output = fixture_dir / "dry_run" / "geocalib_dry_run.json"
    run(
        [
            sys.executable,
            "scripts/run_external_baseline.py",
            "--method",
            "geocalib",
            "--frame-manifest",
            str(frame_manifest),
            "--output-dir",
            str(dry_output.parent),
            "--output-json",
            str(dry_output),
            "--dry-run",
        ]
    )
    dry_run = load_json(dry_output)
    assert_condition(dry_run["dry_run"] is True, "external baseline dry run flag missing")
    assert_condition(dry_run["frame_count"] == 2, "external baseline dry run frame count mismatch")
    assert_condition("provenance" in dry_run, "external baseline dry run missing provenance")


def check_scene_readiness_report() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "scene_readiness_fixture"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    storage_path = fixture_dir / "scene_source.bin"
    storage_path.write_bytes(b"scene readiness source bytes\n")
    scene_card = fixture_dir / "scene_card.json"
    scene_card.write_text(
        json.dumps(
            {
                "scene_id": "readiness_fixture_scene",
                "owner_source": "local regression fixture",
                "access_status": "local_test",
                "license_terms": "internal_regression_only",
                "receipt_date": "2026-07-05",
                "storage_path": str(storage_path),
                "checksum": f"sha256:{sha256_file(storage_path)}",
                "privacy_status": "synthetic_no_people",
                "redistribution_allowed": False,
                "camera_type": "fixed roadside camera",
                "resolution": "64x48",
                "fps": 10.0,
                "duration": 1.0,
                "fixed_ptz_unknown": "fixed",
                "lens_type": "pinhole",
                "weather_lighting": "synthetic",
                "road_type": "synthetic",
                "known_distances": "not_available",
                "calibration_files": "not_available",
                "map_satellite_available": "not_available",
                "lidar_radar_gps_available": "not_available",
                "ground_truth_speed": "not_available",
                "ground_truth_tracks": "not_available",
                "known_av_labels": "not_available",
                "allowed_outputs": "local_test_outputs",
                "notes": "Scene readiness regression fixture.",
            },
            indent=2,
        )
    )

    frames_dir = fixture_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    frame_paths = []
    for idx in range(2):
        frame_path = frames_dir / f"frame_{idx:06d}.jpg"
        frame_path.write_bytes(f"readiness frame {idx}\n".encode("ascii"))
        frame_paths.append(frame_path)
    frame_manifest = frames_dir / "manifest.json"
    frame_manifest.write_text(
        json.dumps(
            {
                "source_video": str(storage_path),
                "output_dir": str(frames_dir),
                "manifest_csv": str(frames_dir / "manifest.csv"),
                "saved_frame_count": len(frame_paths),
                "source_frame_count": len(frame_paths),
                "source_fps": 10.0,
                "source_width": 64,
                "source_height": 48,
                "frames": [
                    {
                        "saved_index": idx,
                        "source_frame": idx,
                        "timestamp_sec": idx / 10.0,
                        "path": str(frame_path),
                    }
                    for idx, frame_path in enumerate(frame_paths)
                ],
                "frame_files": [
                    {
                        "path": str(frame_path),
                        "exists": True,
                        "size_bytes": frame_path.stat().st_size,
                        "sha256": sha256_file(frame_path),
                    }
                    for frame_path in frame_paths
                ],
            },
            indent=2,
        )
    )

    points_path = fixture_dir / "homography_points.json"
    points_path.write_text(
        json.dumps(
            {
                "description": "Scene readiness homography annotation fixture.",
                "input_image": str(frame_paths[0]),
                "warp_output": str(fixture_dir / "bev.jpg"),
                "warp_size": [1280, 720],
                "image_points": [[10.0, 40.0], [50.0, 40.0], [55.0, 15.0], [12.0, 15.0]],
                "world_points": [[0.0, 20.0], [10.0, 20.0], [10.0, 0.0], [0.0, 0.0]],
                "units": "meters_or_arbitrary_bev_units",
                "notes": "Regression fixture only.",
            },
            indent=2,
        )
    )

    report_json = fixture_dir / "readiness_report.json"
    report_md = fixture_dir / "readiness_report.md"
    run(
        [
            sys.executable,
            "scripts/build_scene_readiness_report.py",
            "--scene-card",
            str(scene_card),
            "--frame-manifest",
            str(frame_manifest),
            "--homography-points",
            str(points_path),
            "--output-json",
            str(report_json),
            "--output-md",
            str(report_md),
            "--date",
            "2026-07-05",
        ]
    )
    report = load_json(report_json)
    assert_condition(report["scene_id"] == "readiness_fixture_scene", "readiness scene id mismatch")
    assert_condition(report["lanes"]["scene_registration"]["status"] == "ready", "scene lane should be ready")
    assert_condition(report["lanes"]["frame_ingestion"]["status"] == "ready", "frame lane should be ready")
    assert_condition(report["lanes"]["homography_annotation"]["status"] == "ready", "annotation lane should be ready")
    assert_condition(report["lanes"]["single_frame_geometry"]["status"] == "blocked", "geometry should need output")
    assert_condition(report["claim_ceiling"]["level"] == 2, "readiness report should cap claim at scene ingestion")
    assert_condition("Scene Readiness Report" in report_md.read_text(), "readiness markdown missing title")

    invalid_report = fixture_dir / "invalid_method_report.json"
    run(
        [
            sys.executable,
            "scripts/build_scene_readiness_report.py",
            "--scene-card",
            str(scene_card),
            "--output-json",
            str(invalid_report),
            "--external-methods",
            "bad",
        ],
        expected=2,
    )


def check_handoff_packet_builder() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "handoff_packet_fixture"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    scene_card = fixture_dir / "scene_card.json"
    frame_manifest = fixture_dir / "manifest.json"
    readiness_report = fixture_dir / "readiness_report.json"
    visual_review = fixture_dir / "visual_review.md"
    run_manifest = fixture_dir / "run_manifest.json"

    scene_card.write_text(
        json.dumps(
            {
                "scene_id": "handoff_fixture_scene",
                "storage_path": str(fixture_dir / "source.bin"),
            },
            indent=2,
        )
    )
    frame_manifest.write_text(
        json.dumps(
            {
                "saved_frame_count": 1,
                "frames": [{"path": str(fixture_dir / "frame_000000.jpg")}],
            },
            indent=2,
        )
    )
    readiness_report.write_text(
        json.dumps(
            {
                "scene_id": "handoff_fixture_scene",
                "overall_status": "ready_for_annotation_and_baseline_planning",
                "claim_ceiling": {
                    "level": 2,
                    "wording": "Scene ingestion evidence exists for the handoff fixture.",
                    "missing_for_next_level": ["homography result JSON with provenance"],
                },
            },
            indent=2,
        )
    )
    visual_review.write_text(
        "\n".join(
            [
                "# Handoff Fixture Visual Review",
                "",
                "Accept / revise / reject: accept",
                "Allowed claim level: 2",
                "Claim wording: synthetic packet fixture review",
                "Failure modes: no real imagery",
                "Required follow-up: apply to real scene",
                "",
            ]
        )
    )
    run_manifest.write_text(json.dumps({"exit_code": 0, "notes": "handoff fixture"}, indent=2))

    packet_json = fixture_dir / "handoff_packet.json"
    packet_md = fixture_dir / "handoff_packet.md"
    run(
        [
            sys.executable,
            "scripts/build_handoff_packet.py",
            "--scene-id",
            "handoff_fixture_scene",
            "--scene-card",
            str(scene_card),
            "--frame-manifest",
            str(frame_manifest),
            "--readiness-report",
            str(readiness_report),
            "--visual-review",
            str(visual_review),
            "--run-manifests",
            str(run_manifest),
            "--output-json",
            str(packet_json),
            "--output-md",
            str(packet_md),
            "--date",
            "2026-07-05",
        ]
    )
    packet = load_json(packet_json)
    assert_condition(packet["packet_status"] == "ready_for_review", "handoff packet should be ready")
    assert_condition(packet["claim_summary"]["claim_level"] == 2, "handoff claim level mismatch")
    assert_condition(packet["visual_review_summary"]["decision"] == "accept", "handoff visual decision mismatch")
    assert_condition(packet["artifact_counts"]["run_manifests"] == 1, "handoff manifest count mismatch")
    assert_condition("Scene Handoff Packet" in packet_md.read_text(), "handoff markdown missing title")
    assert_condition("provenance" in packet, "handoff packet missing provenance")

    partial_packet = fixture_dir / "partial_packet.json"
    run(
        [
            sys.executable,
            "scripts/build_handoff_packet.py",
            "--scene-id",
            "partial_fixture_scene",
            "--output-json",
            str(partial_packet),
        ]
    )
    partial = load_json(partial_packet)
    assert_condition(
        partial["packet_status"] == "missing_core_artifacts",
        "partial handoff packet should report missing core artifacts",
    )


def check_public_sample_candidate_scoring() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "public_sample_candidates"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    output_json = fixture_dir / "public_sample_scores.json"
    output_md = fixture_dir / "public_sample_scores.md"
    run(
        [
            sys.executable,
            "scripts/score_public_sample_candidates.py",
            "--candidates",
            "data/public_samples/public_sample_candidates.json",
            "--output-json",
            str(output_json),
            "--output-md",
            str(output_md),
            "--date",
            "2026-07-05",
        ]
    )
    report = load_json(output_json)
    ranked = report["ranked_candidates"]
    assert_condition(report["candidate_count"] >= 6, "expected at least six public-sample candidates")
    assert_condition(ranked[0]["source_id"] == "roundabouthd", "RoundaboutHD should be first public fallback")
    assert_condition(ranked[0]["readiness_score"] >= ranked[-1]["readiness_score"], "candidates are not ranked")
    assert_condition(ranked[0]["decision_band"] == "strong_candidate", "RoundaboutHD should remain strong")
    assert_condition("license review" in ranked[0]["critical_blockers"], "RoundaboutHD license blocker missing")
    assert_condition("provenance" in report, "public sample score report missing provenance")
    assert_condition("Public Sample Intake Decision" in output_md.read_text(), "candidate markdown missing title")

    registry = load_json(ROOT / "data/public_samples/public_sample_candidates.json")
    broken_registry = fixture_dir / "broken_candidates.json"
    del registry["candidates"][0]["decision"]
    broken_registry.write_text(json.dumps(registry, indent=2))
    run(
        [
            sys.executable,
            "scripts/score_public_sample_candidates.py",
            "--candidates",
            str(broken_registry),
            "--output-json",
            str(fixture_dir / "broken_scores.json"),
        ],
        expected=1,
    )


def check_external_source_index_builder() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "external_source_index"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    output_json = fixture_dir / "external_source_index.json"
    output_md = fixture_dir / "external_source_index.md"
    run(
        [
            sys.executable,
            "scripts/build_external_source_index.py",
            "--registry",
            "data/external_sources/calibration_source_registry.json",
            "--output-json",
            str(output_json),
            "--output-md",
            str(output_md),
            "--date",
            "2026-07-05",
        ]
    )
    report = load_json(output_json)
    assert_condition(report["validation_status"] == "ready", "external source index should be ready")
    assert_condition(report["summary"]["source_count"] >= 10, "expected at least ten external sources")
    assert_condition("geocalib" in report["summary"]["first_wave_sources"], "GeoCalib should be first-wave")
    assert_condition("roundabouthd" in report["summary"]["currently_blocked_sources"], "RoundaboutHD should be blocked")
    assert_condition(report["claim_policy"]["source_index_claim_level"] == 0, "source index must remain Level 0")
    assert_condition("provenance" in report, "external source index missing provenance")
    assert_condition("External Source Evidence Index" in output_md.read_text(), "source index markdown missing title")

    registry = load_json(ROOT / "data/external_sources/calibration_source_registry.json")
    broken_registry = fixture_dir / "broken_source_registry.json"
    del registry["sources"][0]["primary_urls"]
    broken_registry.write_text(json.dumps(registry, indent=2))
    run(
        [
            sys.executable,
            "scripts/build_external_source_index.py",
            "--registry",
            str(broken_registry),
            "--output-json",
            str(fixture_dir / "broken_source_index.json"),
        ],
        expected=1,
    )


def check_first_wave_readiness_packet_builder() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "first_wave_readiness"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    output_json = fixture_dir / "first_wave_readiness.json"
    output_md = fixture_dir / "first_wave_readiness.md"
    run(
        [
            sys.executable,
            "scripts/build_first_wave_readiness_packets.py",
            "--source-index",
            "research/results/external_source_index_20260705.json",
            "--baseline-config",
            "data/external_baselines/first_wave_baselines.json",
            "--output-json",
            str(output_json),
            "--output-md",
            str(output_md),
            "--date",
            "2026-07-05",
        ]
    )
    report = load_json(output_json)
    assert_condition(report["packet_status"] == "ready", "first-wave readiness report should be ready")
    assert_condition(report["method_order"] == ["geocalib", "anycalib", "deep_vp"], "method order mismatch")
    assert_condition(len(report["packets"]) == 3, "expected three first-wave packets")
    assert_condition(
        all(packet["execution_status"] == "blocked_until_scene_and_install" for packet in report["packets"]),
        "first-wave execution should remain blocked without scene and install gates",
    )
    assert_condition(
        all(packet["claim_level_before_execution"] == 0 for packet in report["packets"]),
        "readiness packets must remain Level 0 before execution",
    )
    geocalib = next(packet for packet in report["packets"] if packet["method_id"] == "geocalib")
    deep_vp = next(packet for packet in report["packets"] if packet["method_id"] == "deep_vp")
    assert_condition(
        any("intrinsics" in item for item in geocalib["minimum_output_requirements"]),
        "GeoCalib packet should require intrinsics output",
    )
    assert_condition(
        any("vanishing point" in item for item in deep_vp["minimum_output_requirements"]),
        "deep_vp packet should require vanishing point output",
    )
    assert_condition("provenance" in report, "first-wave readiness report missing provenance")
    assert_condition("First-Wave Baseline Readiness Packets" in output_md.read_text(), "readiness markdown missing title")

    baseline_config = load_json(ROOT / "data/external_baselines/first_wave_baselines.json")
    broken_config = fixture_dir / "broken_first_wave_baselines.json"
    del baseline_config["baselines"]["geocalib"]["record_fields"]
    broken_config.write_text(json.dumps(baseline_config, indent=2))
    run(
        [
            sys.executable,
            "scripts/build_first_wave_readiness_packets.py",
            "--source-index",
            "research/results/external_source_index_20260705.json",
            "--baseline-config",
            str(broken_config),
            "--output-json",
            str(fixture_dir / "broken_first_wave_readiness.json"),
        ],
        expected=1,
    )


def check_repo_attempt_packet_builder_and_validator() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "repo_attempt_packet"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    template_packet = fixture_dir / "fixture_scene_geocalib_attempt_packet.json"
    template_md = fixture_dir / "fixture_scene_geocalib_attempt_packet.md"
    run(
        [
            sys.executable,
            "scripts/build_repo_attempt_packet.py",
            "--readiness-json",
            "research/results/first_wave_baseline_readiness_20260705.json",
            "--method",
            "geocalib",
            "--scene-id",
            "fixture_scene",
            "--output-json",
            str(template_packet),
            "--output-md",
            str(template_md),
            "--date",
            "2026-07-05",
        ]
    )
    packet = load_json(template_packet)
    assert_condition(packet["packet_type"] == "external_repo_attempt_packet", "unexpected packet type")
    assert_condition(packet["packet_status"] == "template_ready", "template packet should have no artifacts yet")
    assert_condition(packet["method_id"] == "geocalib", "template packet method mismatch")
    assert_condition("GeoCalib" in template_md.read_text(), "packet markdown should mention the method source")
    run(
        [
            sys.executable,
            "scripts/validate_repo_attempt_packet.py",
            "--packet",
            str(template_packet),
        ]
    )
    run(
        [
            sys.executable,
            "scripts/validate_repo_attempt_packet.py",
            "--packet",
            str(template_packet),
            "--require-complete",
        ],
        expected=1,
    )

    complete_dir = fixture_dir / "complete"
    output_dir = complete_dir / "outputs" / "geocalib" / "fixture_scene"
    output_dir.mkdir(parents=True, exist_ok=True)
    scene_intake = complete_dir / "fixture_scene_intake_bundle.json"
    scene_card = complete_dir / "fixture_scene_card.json"
    frame_manifest = complete_dir / "manifest.json"
    run_plan = complete_dir / "fixture_scene_geocalib_run_plan.json"
    result_json = output_dir / "geocalib_results.json"
    frame_list = output_dir / "frame_list.txt"
    run_manifest = complete_dir / "fixture_scene_geocalib_external_attempt_manifest.json"
    attempt_note = complete_dir / "fixture_scene_geocalib_attempt_20260705.md"
    stdout_path = complete_dir / "stdout.txt"
    for path, payload in [
        (scene_intake, {"scene_id": "fixture_scene", "bundle_status": "ready_for_regression"}),
        (scene_card, {"scene_id": "fixture_scene", "access_status": "regression_fixture"}),
        (frame_manifest, {"scene_id": "fixture_scene", "frames": [{"path": "frame_000001.jpg"}]}),
        (run_plan, {"method": "geocalib", "scene_id": "fixture_scene"}),
        (
            result_json,
            {
                "method": "geocalib",
                "scene_id": "fixture_scene",
                "intrinsics": {"fx": 1000.0, "fy": 1000.0, "cx": 320.0, "cy": 240.0},
                "gravity": [0.0, -1.0, 0.0],
            },
        ),
        (run_manifest, {"exit_code": 0, "command": "regression geocalib command"}),
    ]:
        path.write_text(json.dumps(payload, indent=2))
    frame_list.write_text("frame_000001.jpg\n")
    stdout_path.write_text("regression stdout\n")

    attempt_note.write_text(
        "\n".join(
            [
                "# GeoCalib Attempt",
                "",
                "Date: 2026-07-05",
                "Owner role: Repo runner",
                "Repo URL: https://github.com/cvg/GeoCalib",
                "Commit hash / tag: abcdef1234567890",
                "Paper: https://arxiv.org/abs/2409.06704",
                "Evidence ledger ID: D03",
                "Claim level: 2",
                "Claim wording: GeoCalib produced a local regression fixture output for packet validation.",
                "Artifacts missing for next claim level: real roadside data, manual geometry comparison, and downstream sensitivity comparison",
                "Forbidden wording: GeoCalib was validated against real traffic footage",
                "",
                "## Environment",
                "",
                "OS: regression_fixture_os",
                "Python: regression_fixture_python",
                "CUDA/GPU: regression_fixture_cpu",
                "Install command: python3 -m pip install -e external/GeoCalib",
                "Package versions: torch=regression; geocalib=regression",
                "Checkpoint/model source: regression_checkpoint_source",
                "Checkpoint/model hash: sha256:1111111111111111111111111111111111111111111111111111111111111111",
                "",
                "## Input",
                "",
                "Scene ID: fixture_scene",
                f"Scene card path: {scene_card}",
                "Scene card validation command/result: regression strict validation passed",
                f"Frame manifest JSON path: {frame_manifest}",
                "Frame paths: frame_000001.jpg",
                "Image dimensions: 64x48",
                "Preprocessing: identity resize disabled",
                "",
                "## Command",
                "",
                "```bash",
                "python3 scripts/run_external_baseline.py --method geocalib --frame-manifest fixture --output-dir fixture --output-json fixture",
                "```",
                "",
                "## Output",
                "",
                f"Output path: {result_json}",
                "Output schema: regression geocalib output JSON",
                "Runtime: 0.1 sec",
                "Exit code: 0",
                f"Stdout/stderr path or summary: {stdout_path}",
                "",
                "## Metrics",
                "",
                "Intrinsic output: fx=1000 fy=1000 cx=320 cy=240",
                "Gravity/horizon output: gravity=[0,-1,0]",
                "VP output: not produced by this intrinsic and gravity fixture",
                "Homography/pose output: not produced by this intrinsic and gravity fixture",
                "Uncertainty/confidence: confidence=0.5",
                "Visual output: regression horizon grid path recorded",
                "",
                "## Decision",
                "",
                "Success / failure: success",
                "Failure mode: regression fixture only",
                "Next action: compare on a real approved roadside frame set",
                "Keep / defer / discard: keep",
                "",
            ]
        )
    )

    readiness = load_json(ROOT / "research/results/first_wave_baseline_readiness_20260705.json")
    geocalib = next(item for item in readiness["packets"] if item["method_id"] == "geocalib")
    complete_packet = fixture_dir / "complete_geocalib_attempt_packet.json"
    complete_md = fixture_dir / "complete_geocalib_attempt_packet.md"
    command = [
        sys.executable,
        "scripts/build_repo_attempt_packet.py",
        "--readiness-json",
        "research/results/first_wave_baseline_readiness_20260705.json",
        "--method",
        "geocalib",
        "--scene-id",
        "fixture_scene",
        "--scene-intake-bundle",
        str(scene_intake),
        "--scene-card",
        str(scene_card),
        "--frame-manifest",
        str(frame_manifest),
        "--run-plan-json",
        str(run_plan),
        "--result-json",
        str(result_json),
        "--frame-list",
        str(frame_list),
        "--run-manifest",
        str(run_manifest),
        "--attempt-note",
        str(attempt_note),
        "--dependency-install-approval",
        "regression_install_approval",
        "--install-status",
        "installed_and_recorded",
        "--claim-level",
        "2",
        "--output-json",
        str(complete_packet),
        "--output-md",
        str(complete_md),
        "--date",
        "2026-07-05",
    ]
    for field in geocalib["required_record_fields"]:
        command.extend(["--record-field", f"{field}=regression value for {field}"])
    for requirement in geocalib["minimum_output_requirements"]:
        command.extend(["--satisfied-requirement", requirement])
    run(command)
    complete = load_json(complete_packet)
    assert_condition(
        complete["packet_status"] == "ready_for_completed_validation",
        "complete packet should detect all artifacts",
    )
    run(
        [
            sys.executable,
            "scripts/validate_repo_attempt_packet.py",
            "--packet",
            str(complete_packet),
            "--require-complete",
        ]
    )

    broken = load_json(complete_packet)
    broken["readiness"]["minimum_output_requirements"] = []
    broken_packet = fixture_dir / "broken_geocalib_attempt_packet.json"
    broken_packet.write_text(json.dumps(broken, indent=2))
    run(
        [
            sys.executable,
            "scripts/validate_repo_attempt_packet.py",
            "--packet",
            str(broken_packet),
        ],
        expected=1,
    )


def check_comparison_readiness_report_builder_and_validator() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "comparison_readiness"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    blocked_json = fixture_dir / "blocked_roundabouthd_comparison_readiness.json"
    blocked_md = fixture_dir / "blocked_roundabouthd_comparison_readiness.md"
    run(
        [
            sys.executable,
            "scripts/build_comparison_readiness_report.py",
            "--scene-id",
            "roundabouthd_candidate_scene",
            "--repo-attempt-packets",
            "research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json",
            "research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json",
            "research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json",
            "--output-json",
            str(blocked_json),
            "--output-md",
            str(blocked_md),
            "--date",
            "2026-07-05",
        ]
    )
    blocked_report = load_json(blocked_json)
    assert_condition(
        blocked_report["comparison_status"] == "blocked_missing_scene_evidence",
        "current RoundaboutHD comparison gate should remain blocked",
    )
    run(
        [
            sys.executable,
            "scripts/validate_comparison_readiness_report.py",
            "--report",
            str(blocked_json),
        ]
    )
    run(
        [
            sys.executable,
            "scripts/validate_comparison_readiness_report.py",
            "--report",
            str(blocked_json),
            "--require-comparison",
        ],
        expected=1,
    )

    complete_dir = fixture_dir / "complete"
    output_dir = complete_dir / "outputs" / "geocalib" / "comparison_fixture"
    output_dir.mkdir(parents=True, exist_ok=True)
    scene_intake = complete_dir / "comparison_fixture_intake_bundle.json"
    scene_card = complete_dir / "comparison_fixture_scene_card.json"
    frame_manifest = complete_dir / "manifest.json"
    readiness_report = complete_dir / "comparison_fixture_readiness_report.json"
    handoff_packet = complete_dir / "comparison_fixture_handoff_packet.json"
    homography_points = complete_dir / "comparison_fixture_points.json"
    homography_result = complete_dir / "comparison_fixture_homography.json"
    stability_result = complete_dir / "comparison_fixture_stability.json"
    trajectory_sensitivity = complete_dir / "comparison_fixture_sensitivity.json"
    result_summary = complete_dir / "comparison_fixture_summary.md"
    visual_review = complete_dir / "comparison_fixture_visual_review.md"
    run_plan = complete_dir / "comparison_fixture_geocalib_run_plan.json"
    result_json = output_dir / "geocalib_results.json"
    frame_list = output_dir / "frame_list.txt"
    run_manifest = complete_dir / "comparison_fixture_geocalib_external_attempt_manifest.json"
    attempt_note = complete_dir / "comparison_fixture_geocalib_attempt_20260705.md"
    packet_json = complete_dir / "comparison_fixture_geocalib_repo_attempt_packet_20260705.json"
    stdout_path = complete_dir / "stdout.txt"

    for path, payload in [
        (scene_intake, {"scene_id": "comparison_fixture", "bundle_status": "ready_for_regression"}),
        (scene_card, {"scene_id": "comparison_fixture", "access_status": "regression_fixture"}),
        (frame_manifest, {"scene_id": "comparison_fixture", "frames": [{"path": "frame_000001.jpg"}]}),
        (
            readiness_report,
            {
                "scene_id": "comparison_fixture",
                "overall_status": "ready_for_regression",
                "claim_ceiling": {"level": 4, "wording": "Regression readiness fixture."},
            },
        ),
        (
            handoff_packet,
            {
                "scene_id": "comparison_fixture",
                "packet_status": "ready_for_review",
                "claim_summary": {"claim_level": 4},
            },
        ),
        (
            homography_points,
            {
                "image_points": [[0, 0], [1, 0], [1, 1], [0, 1]],
                "world_points": [[0, 0], [10, 0], [10, 10], [0, 10]],
            },
        ),
        (
            homography_result,
            {
                "homography_img_to_world": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                "mean_reprojection_error_world_units": 0.1,
                "provenance": {"fixture": True},
            },
        ),
        (
            stability_result,
            {
                "per_result_vs_reference": [{"path": str(homography_result)}, {"path": str(homography_result)}],
                "consecutive_drift": [{"mean_displacement_world_units": 0.0}],
                "provenance": {"fixture": True},
            },
        ),
        (
            trajectory_sensitivity,
            {
                "homography_analyses": [{"path": str(homography_result)}],
                "sensitivity_vs_reference": [{"overall_position_rmse_world_units": 0.0}],
                "provenance": {"fixture": True},
            },
        ),
        (run_plan, {"method": "geocalib", "scene_id": "comparison_fixture"}),
        (
            result_json,
            {
                "method": "geocalib",
                "scene_id": "comparison_fixture",
                "intrinsics": {"fx": 1000.0, "fy": 1000.0, "cx": 320.0, "cy": 240.0},
                "gravity": [0.0, -1.0, 0.0],
            },
        ),
        (run_manifest, {"exit_code": 0, "command": "regression geocalib comparison command"}),
    ]:
        path.write_text(json.dumps(payload, indent=2))
    result_summary.write_text("# Comparison Fixture Summary\n\nRegression comparison summary.\n")
    frame_list.write_text("frame_000001.jpg\n")
    stdout_path.write_text("regression stdout\n")

    visual_review.write_text(
        "\n".join(
            [
                "# Comparison Fixture Visual Review",
                "",
                "Date: 2026-07-05",
                "Reviewer role: Geometry verifier",
                "Scene ID: comparison_fixture",
                "Claim level: 4",
                "Claim wording: Regression fixture visual review supports comparison gate structure only.",
                f"Related readiness report: {readiness_report}",
                f"Related calibration output: {homography_result}",
                "Related visual artifact: not_applicable",
                "Forbidden wording: production comparison accepted",
                "",
                "## Inputs",
                "",
                f"Scene card path: {scene_card}",
                f"Frame manifest JSON path: {frame_manifest}",
                f"Calibration output path: {homography_result}",
                "Visual artifact path: not_applicable",
                f"Homography/stability/sensitivity path: {stability_result}, {trajectory_sensitivity}",
                f"External baseline output path: {result_json}",
                "",
                "## Geometry Review",
                "",
                "Source-frame road points plausible: yes_for_regression",
                "BEV road layout plausible: yes_for_regression",
                "Near-field alignment: reviewed",
                "Far-field alignment: reviewed",
                "Horizon/gravity plausible: reviewed",
                "Distortion/cropping/resizing noted: none_in_fixture",
                "Non-planar road risk noted: none_in_fixture",
                "",
                "## Traffic Review",
                "",
                "Vehicle contact points plausible: yes_for_regression",
                "Track overlay plausible: yes_for_regression",
                "Lane or curb alignment plausible: reviewed",
                "Occlusion/weather/lighting issues noted: none_in_fixture",
                "",
                "## Quantitative Cross-Checks",
                "",
                "Reprojection error reviewed: yes",
                "Drift metrics reviewed: yes",
                "Trajectory sensitivity reviewed: yes",
                "Metric scale status: arbitrary regression units",
                "",
                "## Decision",
                "",
                "Accept / revise / reject: accept",
                "Allowed claim level: 4",
                "Failure modes: regression fixture only",
                "Required follow-up: run on approved real scene",
                "Reviewer signoff: comparison_fixture_reviewer",
                "",
            ]
        )
    )

    attempt_note.write_text(
        "\n".join(
            [
                "# GeoCalib Attempt",
                "",
                "Date: 2026-07-05",
                "Owner role: Repo runner",
                "Repo URL: https://github.com/cvg/GeoCalib",
                "Commit hash / tag: abcdef1234567890",
                "Paper: https://arxiv.org/abs/2409.06704",
                "Evidence ledger ID: D03",
                "Claim level: 2",
                "Claim wording: GeoCalib produced a local comparison fixture output for packet validation.",
                "Artifacts missing for next claim level: approved real scene and local geometry comparison",
                "Forbidden wording: GeoCalib production result accepted",
                "",
                "## Environment",
                "",
                "OS: regression_fixture_os",
                "Python: regression_fixture_python",
                "CUDA/GPU: regression_fixture_cpu",
                "Install command: python3 -m pip install -e external/GeoCalib",
                "Package versions: torch=regression; geocalib=regression",
                "Checkpoint/model source: regression_checkpoint_source",
                "Checkpoint/model hash: sha256:1111111111111111111111111111111111111111111111111111111111111111",
                "",
                "## Input",
                "",
                "Scene ID: comparison_fixture",
                f"Scene card path: {scene_card}",
                "Scene card validation command/result: regression strict validation passed",
                f"Frame manifest JSON path: {frame_manifest}",
                "Frame paths: frame_000001.jpg",
                "Image dimensions: 64x48",
                "Preprocessing: identity resize disabled",
                "",
                "## Command",
                "",
                "```bash",
                "python3 scripts/run_external_baseline.py --method geocalib --frame-manifest fixture --output-dir fixture --output-json fixture",
                "```",
                "",
                "## Output",
                "",
                f"Output path: {result_json}",
                "Output schema: regression geocalib output JSON",
                "Runtime: 0.1 sec",
                "Exit code: 0",
                f"Stdout/stderr path or summary: {stdout_path}",
                "",
                "## Metrics",
                "",
                "Intrinsic output: fx=1000 fy=1000 cx=320 cy=240",
                "Gravity/horizon output: gravity=[0,-1,0]",
                "VP output: not produced by this intrinsic and gravity fixture",
                "Homography/pose output: not produced by this intrinsic and gravity fixture",
                "Uncertainty/confidence: confidence=0.5",
                "Visual output: regression horizon grid path recorded",
                "",
                "## Decision",
                "",
                "Success / failure: success",
                "Failure mode: regression fixture only",
                "Next action: compare on approved roadside data",
                "Keep / defer / discard: keep",
                "",
            ]
        )
    )

    readiness = load_json(ROOT / "research/results/first_wave_baseline_readiness_20260705.json")
    geocalib = next(item for item in readiness["packets"] if item["method_id"] == "geocalib")
    packet_command = [
        sys.executable,
        "scripts/build_repo_attempt_packet.py",
        "--readiness-json",
        "research/results/first_wave_baseline_readiness_20260705.json",
        "--method",
        "geocalib",
        "--scene-id",
        "comparison_fixture",
        "--scene-intake-bundle",
        str(scene_intake),
        "--scene-card",
        str(scene_card),
        "--frame-manifest",
        str(frame_manifest),
        "--run-plan-json",
        str(run_plan),
        "--result-json",
        str(result_json),
        "--frame-list",
        str(frame_list),
        "--run-manifest",
        str(run_manifest),
        "--attempt-note",
        str(attempt_note),
        "--dependency-install-approval",
        "regression_install_approval",
        "--install-status",
        "installed_and_recorded",
        "--claim-level",
        "2",
        "--output-json",
        str(packet_json),
        "--date",
        "2026-07-05",
    ]
    for field in geocalib["required_record_fields"]:
        packet_command.extend(["--record-field", f"{field}=regression value for {field}"])
    for requirement in geocalib["minimum_output_requirements"]:
        packet_command.extend(["--satisfied-requirement", requirement])
    run(packet_command)

    complete_json = fixture_dir / "complete_comparison_readiness.json"
    complete_md = fixture_dir / "complete_comparison_readiness.md"
    run(
        [
            sys.executable,
            "scripts/build_comparison_readiness_report.py",
            "--scene-id",
            "comparison_fixture",
            "--scene-intake-bundle",
            str(scene_intake),
            "--scene-card",
            str(scene_card),
            "--frame-manifest",
            str(frame_manifest),
            "--readiness-report",
            str(readiness_report),
            "--handoff-packet",
            str(handoff_packet),
            "--visual-review",
            str(visual_review),
            "--homography-points",
            str(homography_points),
            "--homography-results",
            str(homography_result),
            "--stability-result",
            str(stability_result),
            "--trajectory-sensitivity",
            str(trajectory_sensitivity),
            "--result-summary",
            str(result_summary),
            "--repo-attempt-packets",
            str(packet_json),
            "--output-json",
            str(complete_json),
            "--output-md",
            str(complete_md),
            "--date",
            "2026-07-05",
        ]
    )
    complete_report = load_json(complete_json)
    assert_condition(
        complete_report["comparison_status"] == "ready_for_method_comparison",
        "complete comparison fixture should be ready",
    )
    assert_condition(
        complete_report["claim_policy"]["claim_level"] == 5,
        "complete comparison fixture should support Level 5 entry",
    )
    run(
        [
            sys.executable,
            "scripts/validate_comparison_readiness_report.py",
            "--report",
            str(complete_json),
            "--require-comparison",
        ]
    )

    broken = load_json(complete_json)
    broken["gates"]["external_attempt_packets"]["artifacts"][0]["errors"].append("packet frame manifest mismatch")
    broken["gates"]["external_attempt_packets"]["status"] = "blocked"
    broken_packet = fixture_dir / "broken_comparison_readiness.json"
    broken_packet.write_text(json.dumps(broken, indent=2))
    run(
        [
            sys.executable,
            "scripts/validate_comparison_readiness_report.py",
            "--report",
            str(broken_packet),
            "--require-comparison",
        ],
        expected=1,
    )


def check_paper_evaluation_matrix_builder_and_validator() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    fixture_dir = TMP / "paper_evaluation_matrix"
    fixture_dir.mkdir(parents=True, exist_ok=True)

    output_json = fixture_dir / "paper_evaluation_matrix.json"
    output_md = fixture_dir / "paper_evaluation_matrix.md"
    run(
        [
            sys.executable,
            "scripts/build_paper_evaluation_matrix.py",
            "--output-json",
            str(output_json),
            "--output-md",
            str(output_md),
            "--date",
            "2026-07-05",
        ]
    )
    matrix = load_json(output_json)
    assert_condition(matrix["matrix_type"] == "paper_evaluation_matrix", "paper matrix type changed")
    assert_condition(matrix["maximum_reportable_claim_level"] == 1, "current paper claim ceiling should be Level 1")
    assert_condition(
        matrix["empirical_real_scene_claims_allowed"] is False,
        "current workspace should not allow empirical real-scene claims",
    )
    rows = matrix["claim_level_rows"]
    assert_condition([row["claim_level"] for row in rows] == list(range(9)), "paper matrix levels changed")
    status_by_level = {row["claim_level"]: row["current_status"] for row in rows}
    assert_condition(status_by_level[0] == "ready", "Level 0 should be ready")
    assert_condition(status_by_level[1] == "ready", "Level 1 should be ready")
    assert_condition(
        all(status_by_level[level] == "blocked" for level in range(2, 9)),
        "Levels 2 through 8 should remain blocked",
    )
    level_5 = next(row for row in rows if row["claim_level"] == 5)
    assert_condition(
        any("validate_comparison_readiness_report.py --require-comparison" in gate for gate in level_5["validators_or_gates"]),
        "Level 5 should require the comparison-readiness validator",
    )
    assert_condition("Paper Evaluation Matrix" in output_md.read_text(), "paper matrix markdown missing title")
    run([sys.executable, "scripts/validate_paper_evaluation_matrix.py", "--matrix", str(output_json)])
    run(
        [
            sys.executable,
            "scripts/validate_paper_evaluation_matrix.py",
            "--matrix",
            str(output_json),
            "--require-current-consistency",
        ]
    )

    missing_level = load_json(output_json)
    missing_level["claim_level_rows"] = missing_level["claim_level_rows"][:-1]
    missing_level_json = fixture_dir / "missing_level_paper_evaluation_matrix.json"
    missing_level_json.write_text(json.dumps(missing_level, indent=2))
    run(
        [
            sys.executable,
            "scripts/validate_paper_evaluation_matrix.py",
            "--matrix",
            str(missing_level_json),
        ],
        expected=1,
    )

    forbidden_wording = load_json(output_json)
    forbidden_level = next(row for row in forbidden_wording["claim_level_rows"] if row["claim_level"] == 5)
    forbidden_level["allowed_wording"] = "method superiority proven"
    forbidden_wording_json = fixture_dir / "forbidden_wording_paper_evaluation_matrix.json"
    forbidden_wording_json.write_text(json.dumps(forbidden_wording, indent=2))
    run(
        [
            sys.executable,
            "scripts/validate_paper_evaluation_matrix.py",
            "--matrix",
            str(forbidden_wording_json),
        ],
        expected=1,
    )

    inconsistent = load_json(output_json)
    inconsistent["maximum_reportable_claim_level"] = 5
    inconsistent_json = fixture_dir / "inconsistent_paper_evaluation_matrix.json"
    inconsistent_json.write_text(json.dumps(inconsistent, indent=2))
    run(
        [
            sys.executable,
            "scripts/validate_paper_evaluation_matrix.py",
            "--matrix",
            str(inconsistent_json),
            "--require-current-consistency",
        ],
        expected=1,
    )


def check_frame_extraction() -> None:
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise AssertionError(f"OpenCV/NumPy required for frame extraction regression: {exc}") from exc

    TMP.mkdir(parents=True, exist_ok=True)
    video_path = TMP / "tiny_input.avi"
    frame_dir = TMP / "frames"
    frame_dir.mkdir(parents=True, exist_ok=True)

    writer = cv2.VideoWriter(
        str(video_path),
        cv2.VideoWriter_fourcc(*"MJPG"),
        10.0,
        (64, 48),
    )
    assert_condition(writer.isOpened(), "could not create temporary video")
    for idx in range(12):
        frame = np.zeros((48, 64, 3), dtype=np.uint8)
        frame[:, :, 0] = idx * 10
        frame[:, :, 1] = 255 - idx * 10
        writer.write(frame)
    writer.release()

    stale_frame = frame_dir / "frame_999999.jpg"
    stale_frame.write_bytes(b"stale")
    (frame_dir / "manifest.json").write_text("{}")

    run(
        [
            sys.executable,
            "scripts/extract_frames.py",
            "--video",
            str(video_path),
            "--out-dir",
            str(frame_dir),
            "--every-n-frames",
            "3",
            "--max-frames",
            "3",
        ],
        expected=2,
    )

    run(
        [
            sys.executable,
            "scripts/extract_frames.py",
            "--video",
            str(video_path),
            "--out-dir",
            str(frame_dir),
            "--every-n-frames",
            "3",
            "--max-frames",
            "3",
            "--overwrite",
        ]
    )
    assert_condition(not stale_frame.exists(), "overwrite should remove stale extracted frames")
    manifest = load_json(frame_dir / "manifest.json")
    assert_condition(manifest["saved_frame_count"] == 3, "expected 3 extracted frames")
    assert_condition("provenance" in manifest, "frame manifest missing provenance")
    assert_condition(len(manifest["frames"]) == 3, "expected 3 frame records")
    assert_condition(len(manifest["frame_files"]) == 3, "expected 3 frame file records")
    assert_condition(manifest["frames"][0]["source_frame"] == 0, "first extracted source frame should be 0")
    assert_condition(manifest["frames"][1]["source_frame"] == 3, "second extracted source frame should be 3")
    assert_condition(manifest["frames"][2]["source_frame"] == 6, "third extracted source frame should be 6")
    for frame_record, file_record in zip(manifest["frames"], manifest["frame_files"]):
        frame_path = Path(frame_record["path"])
        assert_condition(frame_path.exists(), f"missing extracted frame {frame_path}")
        assert_condition(file_record["sha256"] == sha256_file(frame_path), "frame hash mismatch")
    with (frame_dir / "manifest.csv").open("r", newline="") as f:
        csv_rows = list(csv.DictReader(f))
    assert_condition(len(csv_rows) == 3, "expected 3 CSV manifest rows")
    assert_condition([int(row["source_frame"]) for row in csv_rows] == [0, 3, 6], "unexpected CSV source frames")
    provenance = manifest["provenance"]
    assert_condition(provenance["inputs"][0]["sha256"] == sha256_file(video_path), "source video hash mismatch")
    assert_condition(provenance["extra"]["saved_frame_count"] == 3, "provenance saved count mismatch")


def check_homography_and_drift() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    homography_path = TMP / "template_homography.json"
    perturbed_path = TMP / "template_shift_x_5px.json"
    stability_path = TMP / "template_pair_stability.json"

    run(
        [
            sys.executable,
            "scripts/compute_homography.py",
            "--points",
            "data/annotations/homography_points.template.json",
            "--output",
            str(homography_path),
        ]
    )
    homography = load_json(homography_path)
    assert_condition(homography["num_inliers"] == 4, "expected 4 homography inliers")
    assert_condition("provenance" in homography, "homography output missing provenance")
    assert_condition(
        homography["mean_reprojection_error_world_units"] < 1e-9,
        "template homography reprojection error should be near zero",
    )

    run(
        [
            sys.executable,
            "scripts/perturb_homography.py",
            "--input",
            str(homography_path),
            "--output",
            str(perturbed_path),
            "--label",
            "shift_x_5px",
            "--image-translate",
            "5",
            "0",
            "--normalize",
        ]
    )
    run(
        [
            sys.executable,
            "scripts/score_homography_stability.py",
            "--results",
            str(homography_path),
            str(perturbed_path),
            "--output",
            str(stability_path),
        ]
    )
    stability = load_json(stability_path)
    assert_condition("provenance" in stability, "stability output missing provenance")
    rows = stability["per_result_vs_reference"]
    assert_condition(len(rows) == 2, "expected reference and one perturbed row")
    assert_condition(rows[0]["mean_displacement_world_units"] == 0.0, "reference drift must be zero")
    assert_condition(
        rows[1]["mean_displacement_world_units"] > 0.1,
        "perturbed homography should produce measurable drift",
    )


def check_trajectory_sensitivity() -> None:
    sensitivity_path = TMP / "trajectory_sensitivity.json"
    run(
        [
            sys.executable,
            "scripts/analyze_trajectory_sensitivity.py",
            "--tracks",
            "data/annotations/vehicle_tracks.synthetic.example.json",
            "--homographies",
            "outputs/homography/template_homography.json",
            "outputs/homography/template_shift_x_5px.json",
            "--output",
            str(sensitivity_path),
            "--warn-position-rmse",
            "0.01",
        ]
    )
    sensitivity = load_json(sensitivity_path)
    assert_condition("provenance" in sensitivity, "trajectory sensitivity output missing provenance")
    assert_condition(
        len(sensitivity["homography_analyses"]) == 2,
        "expected two homography analyses",
    )
    assert_condition(
        len(sensitivity["homography_analyses"][0]["tracks"]) == 2,
        "expected two synthetic tracks",
    )
    comparisons = sensitivity["sensitivity_vs_reference"]
    assert_condition(
        comparisons[0]["overall_position_rmse_world_units"] == 0.0,
        "reference trajectory sensitivity should have zero position RMSE",
    )
    assert_condition(
        comparisons[1]["overall_position_rmse_world_units"] > 0.01,
        "perturbed homography should change projected track positions",
    )
    pair_summary = sensitivity["homography_analyses"][0]["pairwise_ttc_thw"][0]["summary"]
    assert_condition(pair_summary["mean_thw_sec"] is not None, "expected THW summary")


def check_summarizer() -> None:
    markdown_path = TMP / "summary.md"
    csv_path = TMP / "summary.csv"
    run(
        [
            sys.executable,
            "scripts/summarize_calibration_outputs.py",
            "--inputs",
            "outputs/homography/template_homography.json",
            "outputs/homography/template_synthetic_drift_stability.json",
            "--markdown",
            str(markdown_path),
            "--csv",
            str(csv_path),
        ]
    )
    markdown = markdown_path.read_text()
    assert_condition("## Homography Results" in markdown, "summary missing homography section")
    assert_condition("## Stability Results" in markdown, "summary missing stability section")
    assert_condition("## Provenance" in markdown, "summary missing provenance section")
    assert_condition(csv_path.exists(), "summary CSV was not written")


def main() -> int:
    check_validator()
    check_scene_card_validator()
    check_repo_attempt_validator()
    check_visual_review_validator()
    check_access_review_validator()
    check_access_approval_request_builder()
    check_scene_card_from_access_review_builder()
    check_post_approval_scene_workflow_planner()
    check_scene_intake_bundle_validator()
    check_external_baseline_planner()
    check_scene_readiness_report()
    check_handoff_packet_builder()
    check_public_sample_candidate_scoring()
    check_external_source_index_builder()
    check_first_wave_readiness_packet_builder()
    check_repo_attempt_packet_builder_and_validator()
    check_comparison_readiness_report_builder_and_validator()
    check_paper_evaluation_matrix_builder_and_validator()
    check_frame_extraction()
    check_homography_and_drift()
    check_trajectory_sensitivity()
    check_summarizer()
    print("Regression checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
