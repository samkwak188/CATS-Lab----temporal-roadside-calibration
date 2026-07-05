# Active Research Board

Date: 2026-07-05  
Purpose: Track current loop ownership, blockers, and next artifacts.

## Current State

| Lane | Owner Role | Status | Last Artifact | Blocker | Next Artifact |
|---|---|---|---|---|---|
| Manual homography | Geometry verifier | REAL scene done (Loop 2, scale assumed) | `outputs/homography/chiangmai_intersection_homography.json` | scale is assumed, not measured; near-field quad only | mid-field road-plane homography + a measured distance |
| Temporal stability | Geometry verifier | REAL drift measured (Loop 2) | `outputs/homography/chiangmai_intersection_stability.json` | none for near-field; extend to mid-field | stability across more frames/clips |
| Trajectory feature sensitivity | Downstream analyst | REAL homographies, in-quad probe track (Loop 2) | `outputs/trajectory_sensitivity/chiangmai_intersection_sensitivity.json` | no real mid-field track (near-field calib does not cover traffic lanes) | real vehicle track after mid-field calibration |
| Result aggregation | Lead integrator | active and working | `research/results/chiangmai_intersection_summary.md` | none | rerun after every output-producing loop |
| Scene-card validation | Dataset steward | REAL scene registered + strict-validated (Loop 2) | `data/scenes/chiangmai_intersection.json` | none | second real scene when available |
| Dataset access | Dataset steward | policy exists, inventory validator ready | `research/dataset_access_plan.md` | no approved dataset or lab footage | first scene card plus frame manifest |
| Public sample intake | Dataset steward | implemented and regression-tested | `research/results/public_sample_intake_decision_20260705.md` | license/access approval before any public download | approved RoundaboutHD or lab scene card |
| Public access review | Dataset steward | implemented and regression-tested | `research/results/roundabouthd_access_review_20260705.md` | RoundaboutHD is conditional, not approved | approved access review or lab-data approval note |
| Access approval request | Dataset steward | implemented and regression-tested | `research/results/roundabouthd_approval_request_20260705.md` | mentor/data-steward decisions not recorded | updated access review with approval decisions |
| Scene-card generation | Dataset steward | implemented and regression-tested | `scripts/build_scene_card_from_access_review.py` | no approved access review or source storage | generated strict-ready real scene card |
| Post-approval workflow plan | Lead integrator | implemented and regression-tested | `research/results/roundabouthd_post_approval_workflow_plan_20260705.md` | no approved access review or source storage | first `ready_to_execute` real-scene workflow plan |
| Scene intake bundle | Lead integrator | implemented and regression-tested | `scripts/validate_scene_intake_bundle.py` | no approved real scene artifacts | first real-scene intake bundle report |
| Scene readiness intake | Lead integrator | implemented and regression-tested | `scripts/build_scene_readiness_report.py` | no real scene for applied report | first real-scene readiness report |
| Visual review gate | Geometry verifier | implemented and regression-tested | `scripts/validate_visual_review_note.py` | no real visual artifacts | first real-scene visual review note |
| Mentor handoff packet | Lead integrator | implemented and regression-tested | `scripts/build_handoff_packet.py` | no real scene packet | first real-scene handoff packet |
| Repo attempt validation | Lead integrator | implemented and regression-tested | `scripts/validate_repo_attempt_note.py` | no output-producing real attempt | first validated real repo attempt note |
| Repo attempt packet gate | Lead integrator | implemented and regression-tested | `research/loop_1x_repo_attempt_packet_gate.md` | no approved scene, install, or output artifacts | completed first-wave repo attempt packet |
| Comparison readiness gate | Lead integrator | implemented and regression-tested | `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md` | no approved scene, local controls, completed external packets, or comparison summary | first `ready_for_method_comparison` report |
| External baseline run planning | Lead integrator | implemented and regression-tested | `scripts/plan_external_baseline_run.py` | no real scene for applied plan | first real-scene run plan |
| First-wave baseline readiness | Lead integrator | implemented and regression-tested | `research/results/first_wave_baseline_readiness_20260705.md` | no approved scene or dependency install approval | first scene-specific GeoCalib/AnyCalib/deep_vp run plan |
| GeoCalib baseline | Repo runner | validated source-inspection note, readiness-bound packet template ready, not attempted | `research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.md` | no local frame set and no install approval | output-producing repo attempt note plus completed packet |
| AnyCalib baseline | Repo runner | validated source-inspection note, readiness-bound packet template ready, not attempted | `research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.md` | no local frame set and no install approval | output-producing repo attempt note plus completed packet |
| deep_vp baseline | Repo runner | validated source-inspection note, readiness-bound packet template ready, not attempted | `research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.md` | no traffic clip/frame folder and no pretrained model | output-producing repo attempt note plus completed packet |
| External research landscape | Literature scout | refreshed 2026-07-05 | `research/loop_1g_external_research_landscape.md` | no empirical frame set | use decision bands for Loop 2 |
| External source index | Literature scout | implemented and regression-tested | `research/results/external_source_index_20260705.md` | no local reproduction claim from source evidence alone | refresh before baseline reprioritization |
| Claim-evidence control | Lead integrator | rubric added | `research/claim_evidence_rubric.md` | no real-scene evidence above Level 1 | apply rubric to first real scene |
| Paper evaluation matrix | Lead integrator | implemented and regression-tested | `research/results/paper_evaluation_matrix_20260705.md` | no real-scene evidence above Level 1 | regenerate after first real scene or comparison-ready report |
| Downstream behavior | Downstream analyst | research framed, not applied | `research/annotated_bibliography.md` | no metric-scale world tracks (scale assumed) | measured/ground-truth scale, then behavior features |
| First real scene | Lead integrator | done (Loop 2), reached Level 4 | `research/results/loop_02_chiangmai_intersection_first_real_scene.md` | scale assumed; no ground truth | mid-field calibration + measured distance or GT dataset |

## Handoff Rules

- A lane moves from `source verified` to `attempted` only when a command is run locally or a blocker is documented with exact command and environment.
- External repo lanes must pass `scripts/validate_repo_attempt_note.py` before status changes from `source verified` to `attempted`.
- First-wave external repo lanes must pass `scripts/validate_repo_attempt_packet.py --require-complete` before status changes from source verified to locally attempted.
- Learned-baseline comparison lanes must pass `scripts/validate_comparison_readiness_report.py --require-comparison` before methods are ranked or used in mentor-facing comparison claims.
- Paper-facing wording, table lists, and figure lists must pass `scripts/validate_paper_evaluation_matrix.py` and match the matrix claim ceiling before being used in drafts.
- First-wave external repo lanes must have a generated run plan before dependency setup or output-producing attempts.
- Baseline selection changes should be backed by `scripts/build_external_source_index.py`; source-index evidence remains Level 0 until local execution exists.
- First-wave external baselines should have readiness packets from `scripts/build_first_wave_readiness_packets.py` before dependency setup or scene-specific run planning.
- Public data must have an access-review note that passes `scripts/validate_access_review_note.py --require-approved` before download, scene-card registration, frame extraction, or public display.
- After approval and source storage, generate a post-approval workflow plan and require `workflow_status=ready_to_execute` before running the ingestion sequence.
- A real scene card should be generated from an approved access review with `scripts/build_scene_card_from_access_review.py`, then pass strict validation.
- A real scene intake package must pass `scripts/validate_scene_intake_bundle.py` before method comparison; mentor-facing scene review should pass it with `--require-handoff`.
- A real scene must have a readiness report before method comparison or mentor-facing claims.
- A geometry result must have a validated visual-review note before mentor-facing geometry claims.
- Mentor-facing review must use a generated handoff packet that indexes artifacts and current claim ceiling.
- A lane moves to `validated` only when an output artifact exists and is summarized in a result table.
- A lane moves to `claim-ready` only when the evidence matches the claim level in `research/benchmark_protocol.md`.

## Immediate Next Decision

Loop 2 broke the data blocker: a public CC BY-SA clip (`chiangmai_intersection`) was ingested and run through the full pipeline, reaching Level 4 (real temporal-drift detection) with an explicitly assumed scale. The two highest-value next steps are: (1) calibrate the mid-field road plane so real vehicle tracks project sanely (the near-field quad does not cover the traffic lanes); and (2) obtain one measured in-scene distance or an approved ground-truth dataset (e.g. BrnoCompSpeed) to convert Level 3-4 geometry into Level 6 metric analytics. Until scale is proven, no metric-speed or behavior claim may be made. RoundaboutHD remains conditional, not approved.
