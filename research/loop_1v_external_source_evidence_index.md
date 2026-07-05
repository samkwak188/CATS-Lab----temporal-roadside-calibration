# Loop 1V: External Source Evidence Index

Date: 2026-07-05

## Purpose

Loop 1V converts the external research landscape into a structured, validated source index. The project already had prose notes for papers, GitHub repositories, datasets, and challenge sources. This loop makes that evidence machine-checkable and directly tied to method decisions, claim boundaries, and preconditions.

The goal is to preserve professional research discipline: external sources can justify what to run next, but they do not prove local reproduction or empirical calibration.

## Plan

- Refresh the first-wave and watchlist source set from primary sources.
- Add a structured registry for methods, datasets, challenge reports, and conference/watchlist sources.
- Add a generator that validates the registry and emits JSON/Markdown reports.
- Keep every source tied to a project use, claim boundary, preconditions, setup risk, data-access risk, evidence strength, and decision band.
- Regression-test a valid registry and an intentionally broken registry.
- Update workflow, method, bibliography, board, evidence, provenance, and loop-log documents.

## Implement

Added:

- `data/external_sources/calibration_source_registry.json`
- `scripts/build_external_source_index.py`
- `research/results/external_source_index_20260705.json`
- `research/results/external_source_index_20260705.md`
- `research/loop_1v_external_source_evidence_index.md`

Updated:

- `scripts/run_regression_checks.py`
- `research/multi_agent_reproduction_workflow.md`
- `research/active_research_board.md`
- `research/method_matrix.md`
- `research/annotated_bibliography.md`
- `research/conference_challenge_watchlist.md`
- `research/output_provenance_contract.md`
- `research/evidence_ledger.md`
- `camera_calibration_deep_research_plan.md`
- `research/loop_log.md`

## Apply

The generated source index covers 12 sources:

| Decision Band | Sources |
|---|---|
| `run_first_after_real_frames` | GeoCalib |
| `run_second_after_geocalib` | AnyCalib |
| `run_preview_after_intrinsics_baselines` | deep_vp |
| `use_if_map_alignment_exists` | TrafficLab-3D |
| `blocked_until_access_approval` | RoundaboutHD |
| `defer_until_line_branch` | SOFI |
| `defer_to_multimodal_branch` | RCooper, TUMTraf-V2X |
| `watch_and_defer` | RESOLVE |
| `watchlist_only` | AI City Challenge 2026 |
| `use_as_validation_warning` | DriveX/TUMTraf BEV fusion report |
| `track_not_first_wave` | CalibAnyView |

First-wave method decision after this loop:

1. Manual homography and temporal stability still remain mandatory local controls after approved scene intake.
2. GeoCalib is the first deep single-image baseline after real frames exist.
3. AnyCalib is the second baseline for model-agnostic intrinsics and distortion sensitivity.
4. deep_vp is the first traffic-specific VP preview after intrinsic baselines.
5. TrafficLab-3D is a branch only if map or satellite alignment exists.
6. SOFI, RCooper, TUMTraf-V2X, RESOLVE, and CalibAnyView remain scoped branches, not first-wave blockers.

## Claim Boundary

The external source index is Level 0 evidence:

```text
External source evidence and planning only; no local reproduction or empirical calibration is proven by this index.
```

Before any method-level claim, require:

- approved scene intake bundle
- local command execution
- run manifest
- validated repo attempt note
- artifact-specific visual or numeric review

## Verify

Verification commands:

```bash
python3 scripts/build_external_source_index.py --help
python3 scripts/build_external_source_index.py \
  --registry data/external_sources/calibration_source_registry.json \
  --output-json research/results/external_source_index_20260705.json \
  --output-md research/results/external_source_index_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1v_external_source_index_manifest.json \
  --command "external source registry, source-index generator, generated source report, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs data/external_sources/calibration_source_registry.json scripts/build_external_source_index.py scripts/run_regression_checks.py research/results/external_source_index_20260705.json research/results/external_source_index_20260705.md research/loop_1v_external_source_evidence_index.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/annotated_bibliography.md research/conference_challenge_watchlist.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs data/external_sources/calibration_source_registry.json scripts/build_external_source_index.py scripts/run_regression_checks.py research/results/external_source_index_20260705.json research/results/external_source_index_20260705.md research/loop_1v_external_source_evidence_index.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/annotated_bibliography.md research/conference_challenge_watchlist.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1V external source evidence index"
```

Verified evidence:

- source-index generator CLI prints expected help
- generated source index reports `validation_status=ready`
- generated source index covers 12 sources
- generated source index marks GeoCalib, AnyCalib, and deep_vp as first-wave sources
- generated source index marks RoundaboutHD as currently blocked
- regression validates the source-index builder and fails an intentionally broken registry
- generated index includes provenance
- existing homography, scene-card, access-review, approval-request, post-approval workflow, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass
- script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`
- hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches
- run manifest is recorded at `research/run_manifests/loop_1v_external_source_index_manifest.json`

## Result

Loop 1V gives the project a validated external-source backbone. Future method choices can now reference a single structured index rather than scattered prose. The next real empirical step is still blocked by data access, but the baseline order and evidence boundaries are now firmer.

## Next Loop

If approval remains unavailable, the next non-data loop should convert the first-wave source decisions into per-method run readiness packets for GeoCalib, AnyCalib, and deep_vp, including exact output fields expected before a repo attempt note can claim local reproduction.
