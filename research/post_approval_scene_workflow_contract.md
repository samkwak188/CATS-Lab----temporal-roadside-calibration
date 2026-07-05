# Post-Approval Scene Workflow Contract

Date: 2026-07-05

Purpose: Define the exact command sequence used after a lab video or public sample has approval, source storage, and a single-scene ID.

## Scope

`scripts/plan_post_approval_scene_workflow.py` is a planner, not an executor. It writes a JSON and optional Markdown command plan for the first real-scene ingestion path:

```text
approved access review -> generated scene card -> strict scene-card validation -> frame extraction -> readiness report -> handoff packet -> scene-intake bundle -> run manifest
```

The planner exists to prevent manual drift between governance approval, source storage, scene registration, and downstream calibration claims.

## Command

```bash
python3 scripts/plan_post_approval_scene_workflow.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene> \
  --storage-path data/raw_videos/<scene>.mp4 \
  --output-json research/results/<scene>_post_approval_workflow_plan.json \
  --output-md research/results/<scene>_post_approval_workflow_plan.md \
  --date <YYYY-MM-DD>
```

By default, the plan points to:

| Artifact | Default Path |
|---|---|
| scene card | `data/scenes/<scene>.json` |
| scene-card plan JSON | `research/results/<scene>_scene_card_plan.json` |
| scene-card plan Markdown | `research/results/<scene>_scene_card_plan.md` |
| frame manifest | `data/frames/<scene>/manifest.json` |
| readiness report JSON | `research/results/<scene>_readiness_report.json` |
| readiness report Markdown | `research/results/<scene>_readiness_report.md` |
| handoff packet JSON | `research/results/<scene>_handoff_packet.json` |
| handoff packet Markdown | `research/results/<scene>_handoff_packet.md` |
| intake bundle JSON | `research/results/<scene>_intake_bundle.json` |
| intake bundle Markdown | `research/results/<scene>_intake_bundle.md` |
| workflow run manifest | `research/run_manifests/<scene>_post_approval_workflow_manifest.json` |

## Status Values

| Status | Meaning | Exit Code |
|---|---|---:|
| `ready_to_execute` | access review passes `--require-approved` and storage path is an existing file | 0 |
| `blocked_access_review` | access review is missing, invalid, conditional, rejected, or not ingestion-approved | 1 |
| `blocked_storage_missing` | access approval passed, but the declared source path does not exist | 1 |
| `blocked_storage_not_file` | access approval passed, but the declared source is not a single video file | 1 |
| `invalid_arguments` | frame extraction interval or cap is invalid | 2 |

When blocked, the planner still writes the JSON/Markdown plan so the blocker can be inspected and handed off.

## Planned Steps

| Step | Gate |
|---|---|
| `01_validate_access_review` | confirms approval before any data use |
| `02_generate_scene_card` | maps the approved review and source path into a canonical scene card |
| `03_validate_scene_card_strict` | verifies metadata, storage, and checksum before extraction |
| `04_extract_frames` | creates frame files plus hashed CSV/JSON manifests |
| `05_build_readiness_report` | states current claim ceiling and missing artifacts |
| `06_build_handoff_packet` | indexes artifacts for mentor-facing review |
| `07_validate_scene_intake_bundle` | verifies all intake artifacts refer to the same scene |
| `08_record_execution_manifest` | records execution only after the prior steps pass |

All steps after the access validator are disabled unless the full preflight is ready.

## Claim Boundary

This planner supports only tooling and workflow-readiness claims until the planned commands are actually run on approved data. It does not prove calibration performance, scene readiness, or reproduction by itself.

The first real-scene method comparison may start only after `07_validate_scene_intake_bundle` passes with `--require-handoff`.

## Regression Coverage

`scripts/run_regression_checks.py` verifies:

- a synthetic approved access review plus source file produces `ready_to_execute`
- the command order is stable
- every command is enabled in the approved path
- the plan includes provenance
- the current conditional RoundaboutHD review produces `blocked_access_review`
- blocked plans enable only the access-validator step
