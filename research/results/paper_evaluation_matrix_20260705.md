# Paper Evaluation Matrix

Date: 2026-07-05
Matrix status: ready_for_planning
Maximum reportable claim level: 1
Maximum reportable wording: Source-backed planning and local tooling/synthetic-fixture readiness only.
Empirical real-scene claims allowed: false

## Claim-Level Matrix

| Level | Claim | Current Status | Paper Section | Required Tables | Required Figures/Plots |
|---:|---|---|---|---|---|
| 0 | Source/readiness | ready | Related Work and Source Selection | source inventory table; baseline decision table; dataset access table | source-decision flow diagram |
| 1 | Local smoke test | ready | Reproducibility Infrastructure | tool coverage table; synthetic output inventory; regression manifest table | synthetic drift plot; trajectory sensitivity bar chart |
| 2 | Scene ingestion | blocked | Data and Scene Registration | scene metadata table; frame extraction table; license/privacy table | sample frame contact sheet only if allowed by access review |
| 3 | Single-frame geometry | blocked | Single-Frame Geometry Baselines | control-point table; homography metric table; visual review decision table | source frame overlay; BEV or warped road-plane figure |
| 4 | Temporal stability | blocked | Temporal Stability Evaluation | drift summary table; per-anchor displacement table; failure-mode table | anchor drift plot; frame-to-frame drift plot |
| 5 | Learned baseline comparison | blocked | Learned Baseline Comparison | method comparison table; assumption/output-schema table; runtime and setup-risk table | intrinsics/gravity/VP comparison plot; same-frame qualitative panel |
| 6 | Metric traffic analytics | blocked | Traffic Analytics Utility | traffic-feature table; sensitivity table; ground-truth comparison table | speed profile plot; TTC/THW stability plot; trajectory overlay |
| 7 | Research contribution | blocked | Research Contribution Evaluation | ablation table; cross-scene generalization table; failure taxonomy table | method architecture diagram; ablation trend plot; failure-case panel |
| 8 | AV-like behavior inference | blocked | AV-like Behavior Inference | classification table; feature-stability table; bias/confound table | ROC or precision-recall plot; calibration curve; feature attribution plot |

## Level 0: Source/readiness

- Allowed wording: Primary sources and candidate baselines have been inspected and organized for future execution.
- Forbidden wording: Do not claim local reproduction, calibration quality, or empirical traffic results.
- Current status: ready
- Blocked reason: not blocked

Required artifacts:
- evidence ledger
- external source index
- annotated bibliography
- method matrix

Required metrics:
- source count
- first-wave baseline order
- blocked-source count

Validators or gates:
- scripts/build_external_source_index.py

## Level 1: Local smoke test

- Allowed wording: Local tools run on templates and synthetic fixtures with provenance and regression coverage.
- Forbidden wording: Do not claim real-scene calibration or learned-method performance.
- Current status: ready
- Blocked reason: not blocked

Required artifacts:
- synthetic homography outputs
- synthetic drift outputs
- trajectory sensitivity fixture
- run manifests

Required metrics:
- reprojection error
- anchor displacement
- position/speed sensitivity

Validators or gates:
- scripts/run_regression_checks.py
- python3 -m py_compile
- rg hygiene scan

## Level 2: Scene ingestion

- Allowed wording: A real or approved scene is registered and reproducible.
- Forbidden wording: Do not claim geometry, speed, or learned baseline results.
- Current status: blocked
- Blocked reason: no approved real scene or strict scene card exists

Required artifacts:
- approved access review
- strict scene card
- raw video checksum
- frame manifest with hashes
- scene intake bundle

Required metrics:
- frame count
- resolution
- fps
- checksum verification

Validators or gates:
- scripts/validate_access_review_note.py --require-approved
- scripts/validate_scene_card.py --require-storage --strict
- scripts/validate_scene_intake_bundle.py --require-handoff

## Level 3: Single-frame geometry

- Allowed wording: One frame has a validated road-plane geometry estimate.
- Forbidden wording: Do not claim temporal stability, metric speed, or automatic robustness.
- Current status: blocked
- Blocked reason: no real frame annotations or visual review exist

Required artifacts:
- homography annotations
- homography JSON
- visual review note
- run manifest

Required metrics:
- mean reprojection error
- max reprojection error
- near/far field qualitative decision

Validators or gates:
- scripts/validate_homography_points.py --require-image
- scripts/compute_homography.py
- scripts/validate_visual_review_note.py --require-artifacts

## Level 4: Temporal stability

- Allowed wording: Geometry stability or drift behavior is measured over frames or clips.
- Forbidden wording: Do not claim downstream feature stability or method superiority.
- Current status: blocked
- Blocked reason: no real time-separated geometry outputs exist

Required artifacts:
- two or more comparable homography/candidate outputs
- stability JSON
- visual review update
- run manifest

Required metrics:
- mean displacement
- p95 displacement
- max displacement
- consecutive drift

Validators or gates:
- scripts/score_homography_stability.py
- scripts/validate_visual_review_note.py --require-artifacts

## Level 5: Learned baseline comparison

- Allowed wording: External method outputs are fairly compared against local controls on the same frame manifest.
- Forbidden wording: Do not claim superiority, reproduction quality, metric traffic analytics, or full calibration.
- Current status: blocked
- Blocked reason: Comparison-readiness status is blocked_missing_scene_evidence.

Required artifacts:
- completed repo-attempt packet
- external output JSON
- comparison-readiness report
- comparison summary

Required metrics:
- output availability
- runtime
- same-frame gate status
- comparison-readiness status

Validators or gates:
- scripts/validate_repo_attempt_packet.py --require-complete
- scripts/validate_comparison_readiness_report.py --require-comparison

## Level 6: Metric traffic analytics

- Allowed wording: Calibrated trajectories support credible speed, acceleration, lane, TTC, THW, or braking features.
- Forbidden wording: Do not claim physically meaningful speed from arbitrary units.
- Current status: blocked
- Blocked reason: no metric scale, real tracks, or validation target exists

Required artifacts:
- metric scale evidence
- tracks
- trajectory sensitivity JSON
- ground truth or measured-distance validation

Required metrics:
- speed RMSE
- position RMSE
- TTC/THW deltas
- braking feature error

Validators or gates:
- scripts/analyze_trajectory_sensitivity.py
- comparison-readiness hard gate

## Level 7: Research contribution

- Allowed wording: The project improves or clarifies the state of practice under controlled comparison.
- Forbidden wording: Do not claim novelty from infrastructure alone.
- Current status: blocked
- Blocked reason: no real comparison or proposed method evaluation exists

Required artifacts:
- complete baseline comparison
- ablation study
- cross-scene or ground-truth-like validation
- failure analysis

Required metrics:
- primary metric improvement
- stability improvement
- downstream utility improvement
- confidence/failure detection

Validators or gates:
- all lower-level gates
- paper review checklist

## Level 8: AV-like behavior inference

- Allowed wording: Behavior resembles an AV policy or target style under a validated proxy task.
- Forbidden wording: Do not claim autonomous-vehicle identity without labels or fleet metadata.
- Current status: blocked
- Blocked reason: no labels, simulation, or real world-coordinate tracks exist

Required artifacts:
- calibrated trajectories
- labels or controlled simulation
- feature stability evidence
- bias/confound analysis

Required metrics:
- AUROC
- F1
- calibration error
- cross-site generalization

Validators or gates:
- all lower-level gates
- label/simulation audit

## Validation Commands

```bash
python3 scripts/validate_paper_evaluation_matrix.py --matrix research/results/paper_evaluation_matrix_20260705.json
python3 scripts/validate_paper_evaluation_matrix.py --matrix research/results/paper_evaluation_matrix_20260705.json --require-current-consistency
```
