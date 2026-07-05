# Loop 1Y: Comparison Readiness Gate

Date: 2026-07-05

## Plan

- Add a comparison-readiness gate for first-wave external baseline outputs.
- Require scene evidence, local homography control, visual review, temporal stability, downstream sensitivity, completed repo-attempt packets, and a comparison summary before Level 5 comparison claims.
- Enforce same-frame comparability by checking each external attempt packet against the comparison frame manifest.
- Generate the current RoundaboutHD candidate comparison report without claiming comparison readiness.
- Regression-test blocked-current, structural validation, hard-gate rejection, synthetic complete success, and broken external-packet failure.

## Implement

- Added `scripts/build_comparison_readiness_report.py`.
- Added `scripts/validate_comparison_readiness_report.py`.
- Added `research/comparison_readiness_contract.md`.
- Added generated current-state report:
  - `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json`
  - `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md`
- Updated `scripts/run_regression_checks.py`.
- Updated workflow, benchmark, claim, board, method, provenance, external-baseline, handoff, evidence, and top-level plan docs.

## Apply

Current RoundaboutHD candidate report:

- comparison status: `blocked_missing_scene_evidence`
- claim level: `0`
- ready external methods: none

Blocked gates:

- scene evidence
- local geometry control
- visual review
- temporal stability
- downstream sensitivity
- external attempt packets
- comparison summary

This is the correct result. Existing GeoCalib, AnyCalib, and deep_vp packets are templates, not completed attempts.

## Verify

Verification commands:

```bash
python3 scripts/build_comparison_readiness_report.py --help
python3 scripts/validate_comparison_readiness_report.py --help
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/build_comparison_readiness_report.py scripts/validate_comparison_readiness_report.py
python3 scripts/build_comparison_readiness_report.py \
  --scene-id roundabouthd_candidate_scene \
  --repo-attempt-packets research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json \
  --output-json research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md \
  --date 2026-07-05
python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json
python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json \
  --require-comparison
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/validate_repo_attempt_packet.py scripts/validate_comparison_readiness_report.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py scripts/build_first_wave_readiness_packets.py scripts/build_repo_attempt_packet.py scripts/build_comparison_readiness_report.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

Expected hard-gate behavior:

- Structural validation passes for the current blocked report.
- `--require-comparison` fails for the current blocked report.
- Regression builds a synthetic complete report that passes `--require-comparison`.

## Result

Loop 1Y adds the Level 5 entry gate. Future external outputs cannot be compared, ranked, or presented as mentor-ready until they are tied to the same scene and frame manifest as local geometry controls, visual review, stability, downstream sensitivity, and completed attempt packets.

## Next Loop

If approval remains unavailable, the next non-data loop should add a paper-facing evaluation matrix that maps each claim level to tables, plots, and wording for the eventual first real scene.

