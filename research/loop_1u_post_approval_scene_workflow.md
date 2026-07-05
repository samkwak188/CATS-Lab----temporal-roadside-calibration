# Loop 1U: Post-Approval Scene Workflow Planner

Date: 2026-07-05

## Purpose

Loop 1U closes the remaining operational gap before the first real-scene intake. Earlier loops created separate gates for access review, approval request, scene-card generation, frame extraction, readiness reporting, handoff packets, and bundle validation. This loop connects those gates into one ordered command plan that can be generated immediately after approval and source storage are available.

The goal is not to bypass governance. The goal is to make the first approved scene executable without improvising paths, skipping validators, or over-claiming.

## Plan

- Add a planner that consumes an approved access review, scene ID, and approved source-video path.
- Refuse to enable the command sequence unless `scripts/validate_access_review_note.py --require-approved` passes.
- Refuse to enable extraction when the storage path is missing or not a file.
- Emit JSON and Markdown plans with ordered commands, expected outputs, claim gates, blocker fields, and provenance.
- Regression-test both an approved synthetic path and the current blocked RoundaboutHD path.
- Update workflow, access, inventory, board, evidence, provenance, and top-level planning docs.

## Implement

Added:

- `scripts/plan_post_approval_scene_workflow.py`
- `research/post_approval_scene_workflow_contract.md`
- regression coverage in `scripts/run_regression_checks.py`

Generated:

- `research/results/roundabouthd_post_approval_workflow_plan_20260705.json`
- `research/results/roundabouthd_post_approval_workflow_plan_20260705.md`

Updated:

- `research/multi_agent_reproduction_workflow.md`
- `research/dataset_access_plan.md`
- `research/active_research_board.md`
- `research/scene_inventory.md`
- `research/evidence_ledger.md`
- `research/output_provenance_contract.md`
- `research/method_matrix.md`
- `camera_calibration_deep_research_plan.md`
- `research/loop_log.md`

## Apply

The planner writes this sequence:

| Step | Command Target | Gate |
|---|---|---|
| 1 | access-review validator | approval before any data use |
| 2 | scene-card generator | canonical registration from approved review |
| 3 | strict scene-card validator | storage and checksum before frames |
| 4 | frame extractor | hashed frame manifest |
| 5 | readiness report builder | current claim ceiling |
| 6 | handoff packet builder | mentor-facing artifact index |
| 7 | scene-intake bundle validator | complete first-scene gate |
| 8 | run-manifest recorder | execution provenance after success |

Current RoundaboutHD behavior remains blocked. The planner can write a blocked plan for RoundaboutHD, but it cannot enable scene-card generation, frame extraction, readiness reporting, handoff, or bundle validation until the access review changes from `conditional` to `approve` and passes `--require-approved`.

Current blocked plan:

- path: `research/results/roundabouthd_post_approval_workflow_plan_20260705.md`
- status: `blocked_access_review`
- enabled step: `01_validate_access_review`
- disabled steps: scene-card generation, strict scene-card validation, frame extraction, readiness report, handoff packet, scene-intake bundle, execution manifest

## Verify

Verification commands:

```bash
python3 scripts/plan_post_approval_scene_workflow.py --help
# Expected exit: 1, because the current RoundaboutHD review is conditional.
python3 scripts/plan_post_approval_scene_workflow.py \
  --access-review research/results/roundabouthd_access_review_20260705.md \
  --scene-id roundabouthd_candidate_scene \
  --storage-path data/raw_videos/roundabouthd_candidate_scene.mp4 \
  --output-json research/results/roundabouthd_post_approval_workflow_plan_20260705.json \
  --output-md research/results/roundabouthd_post_approval_workflow_plan_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1u_post_approval_scene_workflow_manifest.json \
  --command "post-approval scene workflow planner, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/plan_post_approval_scene_workflow.py scripts/run_regression_checks.py research/results/roundabouthd_access_review_20260705.md research/results/roundabouthd_post_approval_workflow_plan_20260705.json research/results/roundabouthd_post_approval_workflow_plan_20260705.md research/post_approval_scene_workflow_contract.md research/loop_1u_post_approval_scene_workflow.md research/multi_agent_reproduction_workflow.md research/dataset_access_plan.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md research/output_provenance_contract.md research/method_matrix.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/plan_post_approval_scene_workflow.py scripts/run_regression_checks.py research/results/roundabouthd_post_approval_workflow_plan_20260705.json research/results/roundabouthd_post_approval_workflow_plan_20260705.md research/post_approval_scene_workflow_contract.md research/loop_1u_post_approval_scene_workflow.md research/multi_agent_reproduction_workflow.md research/dataset_access_plan.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md research/output_provenance_contract.md research/method_matrix.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1U post-approval scene workflow planner"
```

Verified evidence:

- planner CLI prints expected help
- generated RoundaboutHD plan reports `blocked_access_review`
- regression produces `ready_to_execute` for a synthetic approved access review and source file
- regression checks the exact step order
- regression confirms all commands are enabled only in the approved path
- regression confirms RoundaboutHD remains `blocked_access_review`
- generated plans include provenance
- existing homography, scene-card, access-review, approval-request, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass
- script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`
- hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches
- run manifest is recorded at `research/run_manifests/loop_1u_post_approval_scene_workflow_manifest.json`

## Result

Loop 1U turns the future Loop 2A first-scene intake into a reproducible command sequence. The project now has a clear bridge from approval to executable scene ingestion, while still blocking conditional public data.

## Next Loop

Loop 2A should execute this planner only after one of these exists:

- an approved lab-data note plus stored source video
- an updated public access review that passes `scripts/validate_access_review_note.py --require-approved` plus stored source video

If approval is still unavailable, the next useful loop is a mentor-facing decision loop: collect answers to `research/results/roundabouthd_approval_request_20260705.md` or obtain an equivalent lab-footage approval note.
