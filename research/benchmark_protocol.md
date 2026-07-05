# Benchmark Protocol: Temporal Roadside Camera Calibration

Date: 2026-07-04  
Status: Loop 1F protocol, ready for first real fixed-camera video

## Purpose

This protocol turns the research plan into a defensible experiment sequence. The core claim to test is not simply "a method estimates a camera matrix." The claim is:

```text
A calibration method is useful when it improves stable world-coordinate traffic measurements across time.
```

That means every calibration result should be evaluated against geometry, temporal stability, and downstream traffic behavior features.

## Data Registration Gate

Before running any calibration track on real data:

```bash
python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene>.json \
  --require-storage \
  --strict

python3 scripts/extract_frames.py \
  --video data/raw_videos/<scene>.mp4 \
  --out-dir data/frames/<scene> \
  --every-n-frames 60 \
  --max-frames 20
```

Required ingestion artifacts:

- validated scene card at `data/scenes/<scene>.json`
- frame CSV manifest at `data/frames/<scene>/manifest.csv`
- frame JSON manifest with provenance and frame hashes at `data/frames/<scene>/manifest.json`
- scene readiness report at `research/results/<scene>_readiness_report.json`

Use `--overwrite` with `scripts/extract_frames.py` only for an intentional rerun that should replace prior manifests and matching extracted frames.

Build the readiness report after frame extraction:

```bash
python3 scripts/build_scene_readiness_report.py \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-json research/results/<scene>_readiness_report.json \
  --output-md research/results/<scene>_readiness_report.md
```

## Source-Backed Design Rationale

| Finding | Primary Source | Protocol Consequence |
|---|---|---|
| OpenCV separates intrinsic, extrinsic, distortion, reprojection, homography, and pose concepts. | https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html | Keep `K`, distortion, `H`, pose, and reprojection metrics separate. |
| Traffic roadside calibration often depends on vanishing points, vehicle motion, and road/scene lines. | https://www.mdpi.com/1424-8220/23/23/9527 | Record which cues are available in each scene before choosing a method. |
| Planet-scale traffic calibration can use street-level imagery and 3D reconstruction. | https://openaccess.thecvf.com/content/WACV2024/html/Vuong_Toward_Planet-Wide_Traffic_Camera_Calibration_WACV_2024_paper.html | Add a map/street-view branch when video-only calibration is weak. |
| Homography-to-satellite rectification can support braking, speed, deceleration, and safety analysis. | https://arxiv.org/abs/2601.17558 | Treat braking/speed features as downstream validation targets after BEV rectification. |
| Road-geometry calibration is sensitive to far-field errors and planar-road violations. | https://arxiv.org/abs/2605.11900 | Score near-field and far-field anchors separately when real annotations exist. |
| Surveillance cameras can be affected by environmental conditions and small movements. | https://arxiv.org/abs/2308.01086 | Include temporal drift and recalibration tests, not only one-frame homography quality. |
| Calibration errors should be analyzed through bias and uncertainty, including simulation. | https://arxiv.org/abs/2107.13484 | Use controlled perturbations as a pre-real-data validation step. |
| GeoCalib estimates intrinsics and gravity from single images and supports shared intrinsics over images. | https://github.com/cvg/GeoCalib | Use GeoCalib as first modern general baseline on extracted keyframes. |
| AnyCalib estimates intrinsics across camera models and edited/distorted imagery. | https://github.com/javrtg/AnyCalib | Use AnyCalib when videos may be cropped, stretched, or distorted. |
| deep_vp provides a traffic-specific vanishing-point baseline with preview and Brno-style evaluation paths. | https://github.com/kocurvik/deep_vp | Use after manual homography and before custom learning. |
| TUMTraf-V2X and RESOLVE provide calibrated roadside multimodal data. | https://tum-traffic-dataset.github.io/tumtraf-v2x/ and https://github.com/ASU-Suo-Lab/RESOLVE | Use multimodal datasets when claims require ground-truth-like calibration or 3D boxes. |

## Experiment Tracks

### Track A: Manual Road-Plane Homography

Goal: establish a transparent baseline for image-to-road projection.

Required inputs:

- one fixed roadside frame or keyframe
- at least 4 non-collinear road-plane correspondences
- approximate metric, map, or local road-plane coordinates

Required commands:

```bash
python3 scripts/validate_homography_points.py \
  --points data/annotations/<scene>.json \
  --require-image

python3 scripts/compute_homography.py \
  --points data/annotations/<scene>.json \
  --output outputs/homography/<scene>.json
```

Acceptance gates:

- annotation file passes validation
- all required image paths exist
- mean reprojection error is reported
- BEV warp is visually inspected when `warp_output` is configured
- visual review note passes `scripts/validate_visual_review_note.py --require-artifacts`
- far-field points are not silently hidden by a good near-field average

### Track B: Temporal Homography Stability

Goal: measure whether calibration drifts over frames, clips, or methods.

Required inputs:

- two or more homography JSON results
- shared image anchors from either a road ROI grid, an anchor JSON, or source image points

Required command:

```bash
python3 scripts/score_homography_stability.py \
  --results outputs/homography/frame_000.json outputs/homography/frame_300.json \
  --output outputs/homography/stability_scene.json \
  --image-width 1920 \
  --image-height 1080
```

Metrics:

| Metric | Meaning |
|---|---|
| mean anchor displacement | average world-coordinate movement of anchor projections versus reference |
| p95 anchor displacement | near-worst-case but less brittle than max |
| max anchor displacement | worst anchor drift; often reveals far-field instability |
| consecutive drift | frame-to-frame or clip-to-clip calibration movement |

Acceptance gates:

- reference result is explicitly recorded
- anchor set is saved with metrics
- thresholds are reported in world units, not pixels
- unexplained drift is treated as a calibration failure until the scene changed or camera moved

### Track B0: Synthetic Drift Fixture

Goal: verify that the stability metrics detect controlled changes before real footage is available.

Required command:

```bash
python3 scripts/perturb_homography.py \
  --input outputs/homography/<scene>_reference.json \
  --output outputs/homography/<scene>_shift_x_5px.json \
  --label shift_x_5px \
  --image-translate 5 0 \
  --normalize
```

Acceptance gates:

- reference-versus-reference drift is zero
- perturbed homographies produce nonzero anchor displacement
- analysis note states that synthetic drift is not real calibration evidence
- thresholds chosen on synthetic data are treated as provisional until real footage is measured

### Track C: Modern Single-Image Calibration Baselines

Goal: compare learned intrinsic/gravity estimates against homography and road cues.

Methods:

- GeoCalib first
- AnyCalib second
- Perspective Fields or SOFI as diagnostic baselines
- diffusion methods only after the lighter baselines are reproducible

For each method record:

```text
Repo:
Commit:
Environment:
Input frames:
Command:
Output files:
Runtime:
Estimated intrinsics:
Estimated gravity/horizon:
Known assumptions:
Failure notes:
Decision:
```

Before installing or running a first-wave external baseline, generate a run plan:

```bash
python3 scripts/plan_external_baseline_run.py \
  --method geocalib \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --plan-json research/results/<scene>_geocalib_run_plan.json \
  --plan-md research/results/<scene>_geocalib_run_plan.md
```

Use `scripts/run_external_baseline.py --dry-run` to verify input/provenance wiring before heavy dependency setup. Dry-run outputs are not calibration results.

Comparison rules:

- Do not rank intrinsic-only methods as complete traffic calibration.
- Pair `K` or distortion estimates with road-plane `H`, VP, map, or pose evidence.
- Run the same extracted frames for every method.
- Prefer temporal variance and downstream feature stability over a single attractive visualization.

Before using external outputs in a method comparison table, require:

```bash
python3 scripts/build_comparison_readiness_report.py \
  --scene-id <scene> \
  --scene-intake-bundle research/results/<scene>_intake_bundle.json \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --readiness-report research/results/<scene>_readiness_report.json \
  --handoff-packet research/results/<scene>_handoff_packet.json \
  --visual-review research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --homography-points data/annotations/<scene>.json \
  --homography-results outputs/homography/<scene>_reference.json \
  --stability-result outputs/homography/<scene>_stability.json \
  --trajectory-sensitivity outputs/trajectory_sensitivity/<scene>_sensitivity.json \
  --result-summary research/results/<scene>_comparison_summary.md \
  --repo-attempt-packets research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-json research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --output-md research/results/<scene>_comparison_readiness_<YYYYMMDD>.md

python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --require-comparison
```

### Track D: Traffic-Specific Vanishing Point Calibration

Goal: evaluate whether vehicle motion and traffic geometry improve roadside calibration.

Methods:

- deep_vp preview or evaluation workflow
- TLCalib-style line and vehicle cue extraction if reimplemented
- simpler line/vehicle-motion VP baseline if repo setup blocks progress

Required evidence:

- visible lane/road/vehicle direction cues
- VP or horizon visualization
- comparison with manual homography and GeoCalib gravity/horizon output
- visual review note covering horizon/gravity, far-field behavior, and traffic cue plausibility

Failure modes to log:

- curved roads
- weak or missing lane lines
- sparse vehicle observations
- nighttime/weather occlusion
- dominant flow not aligned with road surface assumptions

### Track E: Downstream Traffic and Reward Features

Goal: determine whether calibration quality matters for the mentor's movement/reward/AV-like goal.

Minimum downstream features:

| Feature | Calibration Dependency |
|---|---|
| speed | metric scale and stable ground-plane projection |
| acceleration/deceleration | speed smoothness plus timebase |
| lane position | lane/map alignment |
| TTC/THW | reliable world tracks and vehicle dimensions |
| braking severity | speed/acceleration quality |
| yielding/gap acceptance | trajectory and interaction timing |
| AV-like score | labels or controlled simulation; otherwise only behavior similarity |

Do not claim autonomous vehicle identification unless labels, fleet metadata, or controlled simulated AV behavior are available.

Required sensitivity command after tracks exist:

```bash
python3 scripts/analyze_trajectory_sensitivity.py \
  --tracks data/annotations/<scene>_tracks.json \
  --homographies outputs/homography/<scene>_reference.json outputs/homography/<scene>_candidate.json \
  --output outputs/trajectory_sensitivity/<scene>_sensitivity.json \
  --warn-position-rmse 1.0 \
  --warn-speed-delta 0.5
```

Interpret downstream results as calibration-sensitive unless speed, acceleration, TTC, THW, and braking-feature deltas remain inside scene-appropriate thresholds.

## Result Directory Standard

Use this layout for real experiments:

```text
data/raw_videos/<scene>.mp4
data/scenes/<scene>.json
data/frames/<scene>/
data/frames/<scene>/manifest.csv
data/frames/<scene>/manifest.json
data/annotations/<scene>.json
outputs/homography/<scene>_<frame_or_clip>.json
outputs/homography/<scene>_stability.json
outputs/geocalib/<scene>/
outputs/anycalib/<scene>/
outputs/deep_vp/<scene>/
outputs/trajectory_sensitivity/<scene>_sensitivity.json
research/results/<scene>_analysis.md
research/results/<scene>_comparison_readiness_<YYYYMMDD>.json
research/results/paper_evaluation_matrix_<YYYYMMDD>.json
research/results/calibration_output_summary.md
```

## Result Aggregation

After each loop that creates calibration JSON files, generate a comparison table:

```bash
python3 scripts/summarize_calibration_outputs.py \
  --inputs outputs/homography/*.json \
  --markdown research/results/calibration_output_summary.md \
  --csv outputs/homography/calibration_output_summary.csv
```

Use the Markdown table in mentor-facing notes and the CSV for plotting or later statistical comparisons.

## Output Provenance

Generated calibration JSON files should include embedded provenance. See `research/output_provenance_contract.md`.

For paper-facing or mentor-facing results, require:

- embedded artifact provenance
- loop run manifest
- result aggregation table
- scene card from `research/scene_inventory.md`
- visual-review note for geometry or overlay claims
- handoff packet that indexes scene artifacts and current claim ceiling
- comparison-readiness report before learned-baseline comparison claims
- paper evaluation matrix before paper-facing claim, table, or figure wording is finalized

## Claim Ladder

Use `research/claim_evidence_rubric.md` as the authoritative claim gate. Before drafting paper-facing results, also generate and validate `research/results/paper_evaluation_matrix_<YYYYMMDD>.json` so each claim level is tied to required artifacts, tables, plots, metrics, validators, allowed wording, and forbidden wording. The short version is:

| Claim Level | What Can Be Claimed | Evidence Required |
|---|---|---|
| Source/readiness | source was inspected | URL, date checked, source-specific decision |
| Smoke test | scripts run | help output, syntax compile, synthetic/template result, provenance |
| Scene ingestion | real video/clip is reproducible | strict scene card, checksum, frame manifest |
| Single-frame geometry | one frame rectified | validated correspondences, homography JSON, reprojection error, BEV visual |
| Temporal stability | geometry remains stable | multiple homographies, anchor drift metrics, visual inspection |
| Learned baseline comparison | a repo/method was fairly compared | same frames, exact command, output schema, metric, completed comparison-readiness report |
| Metric traffic analytics | speed/acceleration/lane/TTC/THW features are credible | measured distances, map/satellite alignment, speed ground truth, or calibrated dataset plus sensitivity output |
| Research contribution | proposed method improves state of practice | controlled comparison against manual homography, GeoCalib/AnyCalib, traffic VP/map method, and dataset ground truth |
| AV-like behavior inference | behavior resembles AV policy | calibrated trajectories plus labels, simulation, or carefully stated proxy labels |

## Immediate Next Experiment

1. Place a fixed roadside video in `data/raw_videos/`.
2. Create and validate `data/scenes/<scene>.json`.
3. Extract 5 to 10 representative frames and preserve `manifest.json`.
4. Annotate one near-field and one far-field road-plane point set.
5. Compute manual homographies.
6. Score temporal homography stability.
7. Run GeoCalib on the same frames if dependency installation is approved.
8. Write `research/results/<scene>_analysis.md` with metrics and failures.
