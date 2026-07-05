# Loop 1X: Repo Attempt Packet Gate

Date: 2026-07-05

## Plan

- Add a machine-readable repo-attempt packet for first-wave external baselines.
- Bind each packet to `research/results/first_wave_baseline_readiness_20260705.json` by path and hash.
- Require completed packets to include scene intake, scene card, frame manifest, run plan, output JSON, frame list, run manifest, and validated Markdown attempt note.
- Keep current RoundaboutHD candidate packets at template status because access, scene, frames, installs, and outputs are not approved or present.
- Regression-test template validation, completed validation, and broken readiness mismatch failure.

## Implement

- Added `scripts/build_repo_attempt_packet.py`.
- Added `scripts/validate_repo_attempt_packet.py`.
- Added `research/repo_attempt_packet_contract.md`.
- Added generated GeoCalib, AnyCalib, and deep_vp packet templates for `roundabouthd_candidate_scene`.
- Updated `scripts/run_regression_checks.py`.
- Updated workflow, board, method, repo-attempt, external-baseline, provenance, evidence, and top-level plan docs.

## Apply

Generated packet templates:

- `research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json`
- `research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json`
- `research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json`

Current status:

- GeoCalib: `template_ready`
- AnyCalib: `template_ready`
- deep_vp: `template_ready`

This status is intentional. It proves the future attempt packet shape and readiness binding only. It does not prove dependency installation, local execution, or empirical calibration.

## Verify

Verification commands:

```bash
python3 scripts/build_repo_attempt_packet.py --help
python3 scripts/validate_repo_attempt_packet.py --help
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_20260705.json \
  --method geocalib \
  --scene-id roundabouthd_candidate_scene \
  --output-json research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.md \
  --date 2026-07-05
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_20260705.json \
  --method anycalib \
  --scene-id roundabouthd_candidate_scene \
  --output-json research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.md \
  --date 2026-07-05
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_20260705.json \
  --method deep_vp \
  --scene-id roundabouthd_candidate_scene \
  --output-json research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.md \
  --date 2026-07-05
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/validate_repo_attempt_packet.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py scripts/build_first_wave_readiness_packets.py scripts/build_repo_attempt_packet.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

Verified evidence:

- Packet builder CLI prints expected help.
- Packet validator CLI prints expected help.
- Generated three first-wave packet templates for the RoundaboutHD candidate scene.
- Each generated packet validates against the current readiness JSON.
- Generated packets remain `template_ready` because required scene and output artifacts do not exist.
- Regression validates template packets, rejects incomplete packets under `--require-complete`, validates a synthetic completed packet, and rejects a broken readiness mismatch.
- Existing regression gates still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.

## Result

Loop 1X closes the post-run evidence gap left by readiness packets. Future first-wave external attempts now require both a Markdown repo-attempt note and a JSON packet checked against the readiness source of truth before any lane can move from source verified to locally attempted.

## Next Loop

If approval remains unavailable, the next non-data loop should add a comparison-readiness gate that defines the minimum local geometry, visual review, and downstream sensitivity evidence required before GeoCalib, AnyCalib, or deep_vp outputs can be compared or used in mentor-facing claims.

