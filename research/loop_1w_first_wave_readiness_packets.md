# Loop 1W: First-Wave Baseline Readiness Packets

Date: 2026-07-05

## Purpose

Loop 1W turns the Loop 1V source decisions into method-level readiness packets for the first-wave external baselines:

- GeoCalib
- AnyCalib
- deep_vp

The packets define what each method must record before a future repo attempt can claim local reproduction. They sit between source indexing and scene-specific run planning.

## Plan

- Add a generator that consumes the external source index and first-wave baseline config.
- Verify GeoCalib, AnyCalib, and deep_vp are source-index-backed first-wave methods.
- Emit JSON and Markdown packets with source URLs, claim boundaries, blockers, required record fields, minimum output requirements, and command templates.
- Keep execution blocked until approved scene intake, frame manifest, dependency approval, output artifacts, run manifest, and validated repo attempt note exist.
- Regression-test valid readiness generation and a broken baseline config.
- Update workflow, board, method, evidence, provenance, top-level plan, and loop-log documents.

## Implement

Added:

- `scripts/build_first_wave_readiness_packets.py`
- `research/results/first_wave_baseline_readiness_20260705.json`
- `research/results/first_wave_baseline_readiness_20260705.md`
- `research/loop_1w_first_wave_readiness_packets.md`

Updated:

- `scripts/run_regression_checks.py`
- `research/multi_agent_reproduction_workflow.md`
- `research/active_research_board.md`
- `research/method_matrix.md`
- `research/external_baseline_execution_contract.md`
- `research/output_provenance_contract.md`
- `research/evidence_ledger.md`
- `camera_calibration_deep_research_plan.md`
- `research/loop_log.md`

## Apply

Generated packet status:

| Method | Packet Status | Execution Status |
|---|---|---|
| GeoCalib | `ready_for_scene_specific_planning` | `blocked_until_scene_and_install` |
| AnyCalib | `ready_for_scene_specific_planning` | `blocked_until_scene_and_install` |
| deep_vp | `ready_for_scene_specific_planning` | `blocked_until_scene_and_install` |

Common blockers:

- no approved real scene intake bundle
- no real frame manifest for the method
- external dependencies are not installed or approved
- no output-producing repo attempt note

Minimum method-claim requirements:

- scene-intake bundle ready for mentor review
- method run plan generated from real scene artifacts
- local run output with provenance
- run manifest
- validated repo attempt note with `--require-output`

## Claim Boundary

The readiness packets are Level 0 planning evidence:

```text
First-wave method readiness only; no dependency install, local execution, or empirical calibration is proven.
```

The packets forbid `installed`, `attempted`, `run`, `reproduced`, `validated locally`, and `outperforms baseline` claims until the required output artifacts exist and the repo attempt note passes validation.

## Verify

Verification commands:

```bash
python3 scripts/build_first_wave_readiness_packets.py --help
python3 scripts/build_first_wave_readiness_packets.py \
  --source-index research/results/external_source_index_20260705.json \
  --baseline-config data/external_baselines/first_wave_baselines.json \
  --output-json research/results/first_wave_baseline_readiness_20260705.json \
  --output-md research/results/first_wave_baseline_readiness_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py scripts/build_first_wave_readiness_packets.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1w_first_wave_readiness_manifest.json \
  --command "first-wave baseline readiness packet generator, generated packets, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_first_wave_readiness_packets.py scripts/run_regression_checks.py data/external_baselines/first_wave_baselines.json research/results/external_source_index_20260705.json research/results/first_wave_baseline_readiness_20260705.json research/results/first_wave_baseline_readiness_20260705.md research/loop_1w_first_wave_readiness_packets.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/external_baseline_execution_contract.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/build_first_wave_readiness_packets.py scripts/run_regression_checks.py research/results/first_wave_baseline_readiness_20260705.json research/results/first_wave_baseline_readiness_20260705.md research/loop_1w_first_wave_readiness_packets.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/external_baseline_execution_contract.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1W first-wave baseline readiness packets"
```

Verified evidence:

- readiness packet generator CLI prints expected help
- generated packet report has `packet_status=ready`
- report contains exactly GeoCalib, AnyCalib, and deep_vp packets
- every packet keeps execution blocked until scene and install gates pass
- GeoCalib packet requires intrinsics output
- deep_vp packet requires vanishing-point output
- regression validates the generator and fails an intentionally broken baseline config
- generated packet report includes provenance
- existing homography, scene-card, access-review, approval-request, post-approval workflow, source-index, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass
- script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`
- hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches
- run manifest is recorded at `research/run_manifests/loop_1w_first_wave_readiness_manifest.json`

## Result

Loop 1W gives each first-wave method a concrete readiness contract. When approved frames arrive, the project can generate scene-specific run plans without re-deciding what each external baseline must prove.

## Next Loop

If approval remains unavailable, the next non-data loop should add a repo-attempt packet template that can be filled after each external method run and checked against the readiness packet.
