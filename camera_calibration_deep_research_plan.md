# Deep Research Plan: Roadside Camera Calibration for Trajectory, Reward, and AV-Like Behavior Inference

Date: 2026-07-04  
Workspace source notes: `camera_calibration_research_notes.md`, `chat_context_compact.md`  
Research status: planning and baseline-design document  
Primary target: roadside surveillance video streams for traffic analysis

## 1. Executive Summary

The mentor's starting problem is camera calibration from fixed roadside surveillance video. The long-term research direction from Bofeng is broader: detect vehicle movements, connect movement to a reward or objective signal, and infer which vehicle is autonomous or AV-like.

The research should therefore be framed as a layered system:

```text
video frames
-> camera calibration
-> world-coordinate vehicle tracks
-> speed, acceleration, lane, gap, TTC/THW, interaction features
-> reward / behavior modeling
-> AV-like behavior inference
```

The calibration layer is not the final product. It is the geometric foundation that determines whether downstream speed, trajectory, behavior, and reward estimates are physically meaningful.

The main technical reality is that full monocular recovery of intrinsic parameters, extrinsic pose, translation, scale, and distortion from arbitrary video is underconstrained unless extra assumptions are used. For roadside traffic, useful assumptions include a mostly planar road, lane or curb geometry, vehicle motion directions, known approximate object sizes, vanishing points, map or satellite alignment, and temporal stability of fixed cameras.

The most practical near-term research goal is not to train a new end-to-end model immediately. The correct first stage is to build a reproducible baseline system, compare existing methods, quantify failure modes, and identify the real gap: temporally stable roadside calibration under camera drift, vibration, weather, and imperfect traffic-scene cues.

## 2. Proposed Future Research Goal

### Goal Statement

Develop and evaluate a temporal roadside camera calibration framework that estimates stable camera geometry from surveillance video sequences, then uses calibrated vehicle trajectories to support reward-aware movement analysis and AV-like behavior inference.

### Core Research Question

Can a sequence-based calibration method improve the stability and downstream utility of roadside camera geometry compared with single-frame or static-clip calibration methods?

### Working Hypothesis

A temporal model that aggregates weak geometric cues across frames, including vehicle trajectories, vanishing points, road lines, optical flow, and physically plausible speed constraints, will produce more stable calibration estimates than independent single-frame methods. This should improve downstream trajectory quality and make reward or AV-like behavior analysis less noisy.

### Concrete Output Targets

The research should produce one or more of the following:

| Output | Meaning | Priority |
|---|---|---:|
| `K` | Intrinsic matrix: focal length, principal point, pixel scaling/skew assumptions | High |
| distortion | Lens distortion parameters, if visible or camera is wide-angle/fisheye | Medium |
| `H_img_to_ground(t)` | Time-varying image-to-road-plane homography | Very high |
| `R(t)` | Camera rotation, including pitch, roll, yaw or gravity direction | High |
| `t(t)` / scale | Camera translation or metric scale, only if road/map/object-size priors exist | Medium |
| confidence | Failure detection or uncertainty per estimate | High |
| world tracks | Vehicle trajectories in metric or map coordinates | Very high |
| reward features | Progress, safety margin, comfort, lane compliance, yielding, gap acceptance | Medium |
| AV-like score | Probability or confidence that behavior resembles an AV policy | Long-term |

### Success Criteria

The calibration method should be judged by downstream utility, not only by standalone geometric error.

| Level | Metric | Why It Matters |
|---|---|---|
| Geometry | reprojection error, VP angular error, horizon error, BEV control-point error | Confirms geometric consistency |
| Traffic analytics | speed RMSE, trajectory ADE/FDE in world coordinates, lane-position error | Measures usefulness for traffic systems |
| Temporal stability | frame-to-frame jitter, drift detection latency, robustness after synthetic perturbation | Directly targets wind/vibration/maintenance changes |
| Behavior modeling | TTC/THW stability, braking/yielding detection, reward-feature consistency | Connects calibration to Bofeng's reward direction |
| AV-like inference | AUROC, F1, calibration error, cross-site generalization | Only valid if labels or credible simulated AV baselines exist |

## 3. Problem Decomposition

### 3.1 Camera Model

The standard pinhole model is:

```text
s p = K [R | t] P_w
```

Where:

- `p` is the image point in homogeneous coordinates.
- `P_w` is the 3D world point.
- `K` is the intrinsic matrix.
- `R` and `t` are extrinsic rotation and translation.
- `s` is projective scale.

OpenCV's calibration documentation uses the same projective model and separates intrinsic parameters from extrinsic transformation and lens distortion coefficients. It also notes that intrinsics can be reused when focal length is fixed, while image resizing requires scaling focal lengths and principal point consistently.

Source: https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html

### 3.2 Roadside-Specific Formulation

For traffic cameras, the most useful geometry may be the road-plane transform:

```text
x_ground = H_img_to_ground x_img
```

This homography maps image points on the road plane to bird's-eye-view or metric/map coordinates. It is often more actionable than a full decomposed `K [R | t]` because speed, lane position, gap, TTC, and vehicle trajectories primarily depend on consistent ground-plane projection.

Recommended state representation for a sequence model:

```text
theta_t = {
  K_static,
  distortion_static,
  H_t,
  R_t,
  optional_scale,
  confidence_t
}
```

The model should assume intrinsics change slowly or remain fixed, while extrinsics and homography can drift slightly due to wind, vibration, maintenance, or PTZ movement.

### 3.3 Observability Limits

The following cannot be assumed from arbitrary monocular video alone:

- Metric scale without known distances, object sizes, speed references, maps, LiDAR, radar, GPS, or lane widths.
- Full translation from vanishing points alone.
- Accurate distortion unless the image contains enough lens-distortion evidence.
- Stable road-plane projection if the road is non-planar or heavily occluded.
- AV identity without labels, known fleet information, controlled experiments, or strong behavioral priors.

Therefore, early claims should be conservative:

- Use "AV-like behavior inference" rather than "autonomous vehicle identification" unless true labels are available.
- Use "calibration useful for trajectory/speed estimation" rather than "complete camera parameter recovery" unless full `K`, distortion, `R`, `t`, and scale are validated.

## 4. Literature and Project Map

### 4.1 Foundational and Practical Baselines

| Method | Input | Output | Why It Matters | Source |
|---|---|---|---|---|
| OpenCV checkerboard calibration | Multiple views of known pattern | `K`, distortion, reprojection error | Ground truth learning tool for camera calibration basics | https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html |
| OpenCV homography | 4+ point correspondences or matched features | Planar transform `H` | Minimum practical baseline for road-plane BEV | https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html |
| OpenCV `solvePnP` / calib3d | 3D-2D correspondences plus `K` | Camera pose | Useful when map or measured world points exist | https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html |

These are not the final research contribution, but they are mandatory controls. If a deep model cannot beat or stabilize these baselines under the same inputs, the model is not yet useful.

### 4.2 Traffic and Roadside Calibration

| Method / Resource | Year | Estimates | Assumptions | Code / Data Status | Usefulness |
|---|---:|---|---|---|---|
| DeepCalib | 2018 | Focal length and distortion | General image/video appearance | Official repo, old Python/Keras/TF stack | Historical baseline only; timebox setup |
| Traffic Camera Calibration via Vehicle Vanishing Point Detection / deep_vp | 2021 | Vehicle vanishing points, calibration geometry | Vehicles reveal dominant travel directions | Official repo exists with pretrained/eval instructions | Strong traffic-specific baseline |
| Automatic Roadside Camera Calibration with Transformers / TLCalib | 2023 | Three vanishing points via transformer line clustering | Scene lines plus vehicle optical flow/edges | Paper found; no official repo confirmed | Very close to mentor's topic |
| Toward Planet-Wide Traffic Camera Calibration | 2024 | Intrinsic/extrinsic calibration for in-the-wild traffic cameras | Street-level imagery and 3D reconstruction | Paper/project direction | Strong conceptual reference for scalable calibration |
| Automated Camera Calibration via Homography Estimation with GNNs | 2023 | Homography and derived extrinsics | Intersection topology and synthetic BEV/viewpoint graph | Paper; no official code confirmed | Relevant if map/topology cues are available |
| TrafficLab-3D | Active repo | CCTV-to-satellite projection, detection, tracking, speed, visualization | MP4 CCTV plus Google Maps location; staged calibration | Official repo | Useful workflow reference, not pure automatic calibration |
| Mobile Traffic Camera Calibration from Road Geometry | 2026 | Metric road-plane homography, BEV tracks, speed, heading, cuboids | UAV traffic video, visible road geometry, planar road | Paper | Adjacent but useful homography sensitivity analysis |

Primary sources:

- DeepCalib: https://github.com/alexvbogdan/DeepCalib
- deep_vp: https://github.com/kocurvik/deep_vp
- TLCalib paper: https://www.mdpi.com/1424-8220/23/23/9527
- Planet-Wide Traffic Camera Calibration: https://openaccess.thecvf.com/content/WACV2024/html/Vuong_Toward_Planet-Wide_Traffic_Camera_Calibration_WACV_2024_paper.html
- Homography GNN calibration: https://arxiv.org/abs/2311.02598
- TrafficLab-3D: https://github.com/duy-phamduc68/TrafficLab-3D
- Mobile traffic camera calibration: https://arxiv.org/abs/2605.11900

### 4.3 Modern Monocular Deep Calibration

| Method | Year | Estimates | Strength | Limitation | Source |
|---|---:|---|---|---|---|
| Perspective Fields | 2023 | Per-pixel up vectors and latitude; recover calibration cues | Mature baseline; interpretable dense geometry | Not traffic-specific; not full distortion calibration | https://arxiv.org/abs/2212.03239 |
| GeoCalib | 2024 | Intrinsics and gravity direction; supports pinhole/radial/divisional models | Best immediate modern baseline; inference package, demo, multi-image shared intrinsics | Principal point assumed at image center in default workflow | https://github.com/cvg/GeoCalib |
| MSCC | 2024 | FoV, horizon, zenith VP; pitch/roll derived | Multi-scale transformer reference | No official repo confirmed | https://openaccess.thecvf.com/content/WACV2024/html/Song_MSCC_Multi-Scale_Transformers_for_Camera_Calibration_WACV_2024_paper.html |
| SOFI | 2024 | Zenith VP, horizon line, FoV | Official code/checkpoints; line-query transformer improvement | CUDA ops and line/urban-scene assumptions | https://github.com/SebastianJanampa/SOFI |
| Manhattan Deep Calib | 2024 | Fisheye distortion and rotation under Manhattan-world assumption | Relevant if traffic cameras are fisheye/wide-angle | Project page, not a general traffic-video solution | https://github.com/panasonic-ai/manhattan-deep-calib |
| DiffCalib | 2025 | 4-DoF intrinsic calibration from dense incident map | Modern diffusion baseline with code | Heavier setup; intrinsic-only | https://github.com/zjutcvg/DiffCalib |
| DM-Calib | 2025 | Pinhole intrinsics via diffusion-based calibration | Official inference code | Heavy GPU; intrinsic-only | https://github.com/JunyuanDeng/DM-Calib |
| AnyCalib | 2025 | Model-agnostic intrinsics via dense rays/FoV fields | Strong intrinsic/distortion baseline; multiple camera models | Does not solve gravity/extrinsics alone | https://github.com/javrtg/AnyCalib |
| CalibAnyView | 2026 | Intrinsics and gravity direction for arbitrary number of views | Important future sequence/multi-view direction | Paper found; no public code confirmed | https://arxiv.org/abs/2605.14615 |

Immediate recommendation:

1. Run GeoCalib first on traffic keyframes.
2. Run AnyCalib second for intrinsic/distortion comparison.
3. Add SOFI or Perspective Fields as geometry/line sanity checks.
4. Add one diffusion method only if GPU and setup time are available.
5. Track CalibAnyView, but do not depend on it until code/weights are available.

Loop 1V source-index update: baseline selection is now backed by `research/results/external_source_index_20260705.md`, generated from `data/external_sources/calibration_source_registry.json`. The current structured first-wave external order is GeoCalib, AnyCalib, and deep_vp preview. This source index is Level 0 evidence only; it does not replace local reproduction, run manifests, or repo attempt notes.

Loop 1W readiness update: `research/results/first_wave_baseline_readiness_20260705.md` now defines the minimum output requirements for GeoCalib, AnyCalib, and deep_vp before those methods can be described as attempted or reproduced. All three remain `blocked_until_scene_and_install` until approved scene intake, real frame manifests, dependency approval, run outputs, manifests, and validated repo attempt notes exist.

Loop 1X repo-attempt packet update: `research/loop_1x_repo_attempt_packet_gate.md` now adds a machine-readable packet builder and validator for GeoCalib, AnyCalib, and deep_vp. A first-wave method cannot move to locally attempted until its packet passes `scripts/validate_repo_attempt_packet.py --require-complete`, binding the run to the readiness packet, scene artifacts, output JSON, run manifest, install approval, filled method fields, and validated Markdown attempt note.

Loop 1Y comparison-readiness update: `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md` now defines the Level 5 entry gate before learned baselines can be compared. The current state is `blocked_missing_scene_evidence`; no external output can be ranked or used in mentor-facing comparison claims until scene evidence, local homography controls, visual review, temporal stability, downstream sensitivity, completed repo-attempt packets, and a comparison summary all pass validation on the same frame manifest.

Loop 1Z paper-matrix update: `research/results/paper_evaluation_matrix_20260705.md` now maps Levels 0 through 8 to paper sections, required artifacts, tables, figures or plots, metrics, validators, source anchors, allowed wording, and forbidden wording. The current maximum reportable claim level is 1, and empirical real-scene claims are explicitly disallowed until real scene gates pass.

### 4.4 Roadside and V2X Datasets

| Dataset / Benchmark | Year | What It Provides | Why It Matters | Source |
|---|---:|---|---|---|
| BrnoCompSpeed | 2016/2017 | Fixed traffic videos, speed ground truth, calibration context | Classic speed/calibration benchmark | https://github.com/JakubSochor/BrnoCompSpeed |
| CityFlow / AI City | 2019 onward | Multi-camera traffic tracking and ReID; calibration information in older benchmark context | Multi-camera traffic analytics | https://www.aicitychallenge.org/ |
| highD | 2018 | Drone-extracted highway trajectories for 110,500 vehicles | Human-driving trajectory baseline and reward features | https://levelxdata.com/highd-dataset/ |
| inD | 2020 | Intersection trajectories for vehicles/pedestrians/cyclists | Behavior at intersections | https://levelxdata.com/ind-dataset/ |
| INTERACTION | 2019/2020 | Interactive driving trajectories and maps | Interaction and prediction benchmark | https://interaction-dataset.com/ |
| DAIR-V2X / V2X-Seq | 2022/2023 | Infrastructure/vehicle cooperative data, trajectories, vector maps, traffic lights | Strong source for roadside sequence perception | https://github.com/AIR-THU/DAIR-V2X |
| Interstate-24 3D | 2023 | Multi-camera highway tracking, 3D boxes, continuous trajectories | Directly relevant to roadside tracking and AV impact analysis | https://arxiv.org/abs/2308.14833 |
| TUMTraf-V2X | 2024 | Roadside/onboard camera-LiDAR, 3D boxes, track IDs, GPS/IMU, HD maps | Calibrated roadside cooperative perception | https://tum-traffic-dataset.github.io/tumtraf-v2x/ |
| RCooper | 2024 | Roadside cooperative perception data, detection/tracking benchmarks, calibration folders | Useful when multi-roadside sensors or LiDAR-camera calibration are available | https://github.com/AIR-THU/DAIR-RCooper |
| RoundaboutHD | 2025 | 4K multi-camera roundabout videos, detection/SCT/MCVT, camera modeling | Good nonlinear trajectory benchmark | https://github.com/siri-rouser/RoundaboutHD |
| RESOLVE | 2026 | Roadside camera-LiDAR, 100k+ images, 26k point clouds, 220k boxes | Current multimodal roadside benchmark | https://arxiv.org/abs/2606.31895 |

Dataset strategy:

- Use public traffic videos for initial setup only.
- Current intake decision from Loop 1P: use lab-provided fixed-roadside footage first if approved; otherwise use RoundaboutHD as the first public fallback after license/redistribution review.
- Use BrnoCompSpeed for speed/calibration sanity checks.
- Use BrnoCompSpeed as a later timeboxed speed benchmark because access, storage, and old evaluation code add friction.
- Use DAIR-V2X, TUMTraf-V2X, RCooper, RESOLVE, or Interstate-24 3D when ground truth calibration, multimodal data, or 3D tracks are needed.
- Use highD/inD/INTERACTION for downstream reward/trajectory modeling, not for camera calibration itself.

Loop 2A future goal: register the first real scene by first generating `scripts/plan_post_approval_scene_workflow.py` with `workflow_status=ready_to_execute`, then executing its ordered path: scene-card generation from an approved access review, strict scene-card validation, provenance-bearing frame extraction, scene readiness report, mentor handoff packet, and `scripts/validate_scene_intake_bundle.py --require-handoff`. Entry requires lab data-owner approval or a public access-review note that passes `scripts/validate_access_review_note.py --require-approved`, plus an existing approved source video path.

### 4.5 Downstream Reward and AV-Like Behavior Research

The "reward" part should be treated as inverse reinforcement learning, imitation learning, or behavior scoring over calibrated trajectories.

| Source | Contribution | Use In This Project |
|---|---|---|
| Objective-aware Traffic Simulation via IRL | Learns traffic trajectory imitation while recovering reward/objective signal | Good conceptual bridge from tracks to reward |
| DriveIRL | Uses maximum entropy IRL for real-world autonomous driving trajectory scoring | Useful reward-model reference |
| GAIL | Direct imitation learning framework related to IRL | Baseline for behavior imitation if trajectories are available |
| Are you a robot? Detecting Autonomous Vehicles from Behavior Analysis | Directly studies AV detection from behavior | Important caution and inspiration for AV-like inference |

Primary sources:

- Objective-aware traffic simulation: https://arxiv.org/abs/2105.09560
- DriveIRL: https://arxiv.org/abs/2206.03004
- GAIL: https://papers.nips.cc/paper/2016/hash/cc7e2b878868cbae992d1fb743995d8f-Abstract.html
- AV behavior detection: https://arxiv.org/abs/2403.09571

Important caveat:

Public datasets rarely label whether a vehicle is autonomous. Unless the lab has known AV labels, the responsible near-term target is AV-like behavior classification, not definitive AV identification.

## 5. Recommended Research Baseline Stack

### Baseline Tier 0: Geometry Controls

| Baseline | Deliverable |
|---|---|
| Checkerboard calibration | Understand `K`, distortion, reprojection error |
| Manual road-plane homography | Project vehicle points to BEV/world coordinates |
| OpenCV `solvePnP` with known points | Estimate pose when map/world correspondences exist |

### Baseline Tier 1: Modern General Calibration

| Baseline | Deliverable |
|---|---|
| GeoCalib | Intrinsics, gravity, horizon/grid visualizations over frames |
| AnyCalib | Intrinsic and distortion comparison across camera models |
| Perspective Fields or SOFI | Horizon/up-vector/line-based calibration sanity check |

### Baseline Tier 2: Traffic-Specific Calibration

| Baseline | Deliverable |
|---|---|
| deep_vp | Vehicle-based vanishing point detection and calibration evaluation |
| TLCalib paper reproduction at conceptual level | Understand transformer line-segment clustering for traffic VPs |
| TrafficLab-3D workflow | CCTV-to-satellite homography workflow and downstream analytics |

### Baseline Tier 3: Temporal Calibration Prototype

This is the likely research contribution direction.

Prototype:

```text
Input:
  frame sequence from fixed roadside camera

Intermediate cues:
  line segments
  vehicle detections
  vehicle tracks
  optical flow
  vanishing point estimates
  GeoCalib/AnyCalib/SOFI predictions

Temporal estimator:
  robust median / Kalman filter / smoother / transformer / state-space model

Output:
  stable K, distortion, H_t, R_t, confidence_t

Losses:
  VP consistency
  BEV trajectory smoothness
  speed plausibility
  road-lane alignment
  reprojection consistency
  temporal smoothness with perturbation detection
```

## 6. Experimental Loops

The work should run in loops. Each loop produces an artifact, a metric, and a decision.

### Loop 0: Source and Environment Audit

Goal: build a reproducible research workspace.

Tasks:

- Create folders for `repos/`, `data/`, `frames/`, `outputs/`, `papers/`, and `notes/`.
- Clone or bookmark GeoCalib, AnyCalib, PerspectiveFields/SOFI, deep_vp, TrafficLab-3D.
- Record exact Python/CUDA requirements before installing anything.
- Timebox old dependencies such as DeepCalib.

Output:

- `method_inventory.md`
- reproducibility table
- installation risk notes

Current workspace extension: first-wave external method attempts now require both a Markdown attempt note and a readiness-bound JSON packet generated by `scripts/build_repo_attempt_packet.py` and checked by `scripts/validate_repo_attempt_packet.py`.

Current comparison extension: learned-baseline comparisons now require `scripts/build_comparison_readiness_report.py` and `scripts/validate_comparison_readiness_report.py --require-comparison` before Level 5 wording is allowed.

Current reporting extension: paper-facing claim wording, tables, and figures now require `scripts/build_paper_evaluation_matrix.py` and `scripts/validate_paper_evaluation_matrix.py`. The current matrix allows only Level 0 source planning and Level 1 local tooling/synthetic-fixture readiness.

### Loop 1: Manual Homography and BEV Baseline

Goal: prove the project can convert image coordinates to road-plane coordinates.

Tasks:

- Select one traffic video.
- Extract frames at fixed intervals.
- Manually pick road-plane correspondences using lane markings, crosswalks, curb corners, or map points.
- Compute `H_img_to_ground`.
- Draw BEV grid and project sample vehicle bottom-center points.

Metrics:

- qualitative grid alignment
- control-point reprojection error
- speed sanity check if frame rate and scale are known

Decision:

- If manual homography fails, deep learning will not fix the downstream pipeline yet.

### Loop 2: Modern Single-Image Calibration Baselines

Goal: establish what current general models predict from traffic frames.

Tasks:

- Run GeoCalib on 20 to 100 keyframes.
- Run AnyCalib on the same frames.
- Optionally run Perspective Fields or SOFI.
- Save visualizations: horizon line, gravity/up vectors, virtual grid, predicted intrinsics.

Metrics:

- frame-to-frame variance of focal length/FoV
- frame-to-frame variance of pitch/roll/gravity
- visual plausibility of horizon/grid
- failures under night, rain, occlusion, low texture

Decision:

- If predictions are noisy but centered around plausible values, temporal smoothing is justified.
- If predictions fail systematically, traffic-specific cues must dominate.

### Loop 3: Traffic-Specific Vanishing Point and Road Geometry

Goal: evaluate whether vehicle motion and scene lines produce stronger roadside calibration than general image models.

Tasks:

- Run or inspect deep_vp.
- Implement a simple line-segment VP baseline if deep_vp setup is heavy.
- Compare road-line VP, vehicle-motion VP, and GeoCalib/SOFI horizon outputs.
- Check TLCalib's descriptor idea: scene line segments plus vehicle optical-flow/edge segments.

Metrics:

- VP angular error where labels exist
- horizon consistency
- calibration stability across frames
- downstream BEV track smoothness

Decision:

- If traffic VPs are more stable than general models, use them as sequence cues.
- If traffic VPs fail in curved roads or weak lane markings, fall back to map/homography cues.

### Loop 4: Temporal Drift and Vibration Test

Goal: model the mentor's stated problem: fixed cameras can drift or vibrate.

Tasks:

- Create synthetic perturbations: small rotations, crops, translations, lens-like warps.
- Apply perturbations to traffic clips.
- Test whether single-frame methods detect the perturbation.
- Smooth estimates across time.
- Detect change points when camera geometry shifts.

Metrics:

- drift detection latency
- false positive rate under normal traffic changes
- recovery error after perturbation
- speed/trajectory degradation before and after correction

Decision:

- If temporal filtering improves stability without hiding true shifts, proceed to model-based sequence calibration.

### Loop 5: World Trajectory and Reward Features

Goal: connect calibration to Bofeng's long-term direction.

Tasks:

- Detect and track vehicles.
- Project tracks into BEV/world coordinates.
- Smooth trajectories.
- Compute speed, acceleration, jerk, heading, lane position, TTC, THW, gap acceptance, yielding, braking, and stop-line behavior.
- Build a baseline behavior feature table per vehicle.

Metrics:

- trajectory smoothness
- speed plausibility
- feature stability under small calibration errors
- tracking ID-switch sensitivity

Decision:

- If reward features are highly sensitive to calibration error, calibration remains the main research priority.

### Loop 6: AV-Like Behavior Inference

Goal: test whether reward-like behavior features can classify AV-like motion.

Tasks:

- Start with simulated or labeled AV/human trajectories if available.
- Train a simple classifier over trajectory features.
- Compare against IRL/imitation approaches only after the feature baseline is strong.
- Report results as "AV-like behavior" unless true labels exist.

Metrics:

- AUROC
- F1
- precision at fixed recall
- calibration error of predicted probabilities
- cross-location generalization

Decision:

- If classifier accuracy does not generalize across roads, the model is learning context bias rather than AV behavior.

## 7. Multi-Agent Dynamic Workflow

Use a lightweight multi-agent workflow for research loops. The purpose is not bureaucracy. The purpose is to avoid mixing source gathering, implementation, and validation into one vague activity.

### Roles

| Agent | Responsibility | Output |
|---|---|---|
| Research Scout | Find and verify primary sources, papers, repos, datasets | Source table with claims and URLs |
| Method Analyst | Compare assumptions, outputs, metrics, and failure modes | Method matrix and recommendation |
| Implementation Worker | Set up runnable baselines and scripts | Reproducible commands, outputs, failure logs |
| Validation Critic | Check whether results actually support the claim | Metrics, ablations, error analysis |
| Synthesis Lead | Merge findings into mentor-ready document | Weekly research memo |

### Weekly Loop

```text
1. Select one concrete question.
2. Assign source review and implementation in parallel.
3. Run the smallest reproducible experiment.
4. Save outputs and screenshots.
5. Validate using at least one quantitative metric.
6. Update the research memo.
7. Decide: continue, pivot, or retire the method.
```

### Decision Rules

- A method is "promising" only if it runs or has enough detail to reproduce.
- A method is "traffic-relevant" only if it improves road-plane projection, speed, tracks, VP/horizon, or drift stability.
- A method is "future work" if no code/data exists or assumptions do not match fixed roadside video.
- A result is "mentor-ready" only if it includes input data, method, output visualization, metric, failure case, and next step.

## 8. Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Monocular video is underconstrained | Full `K, R, t, scale` may be impossible | Use road plane, VPs, maps, known dimensions, or V2X data |
| Homography assumes planar road | Grade changes create speed/position errors | Segment road regions; use 3D priors if available |
| Vehicle detection/tracking errors | Bad tracks create fake speed or reward signals | Use track confidence, smoothing, ID-switch checks |
| Calibration errors propagate downstream | Reward features become unreliable | Measure sensitivity of features to perturbations |
| Deep methods fail out of domain | Traffic frames may differ from training data | Use traffic-specific VPs and local validation |
| No AV labels | Cannot prove true AV identity | Frame output as AV-like behavior; seek labeled or simulated data |
| Old repos waste time | Dependency problems can consume the week | Timebox old methods; prioritize modern runnable baselines |
| Metrics mismatch research goal | Low reprojection error may not improve trajectory quality | Optimize and report downstream speed/track metrics |

## 9. One-Week Professional Work Plan

The one-week goal is to become technically conversant and produce a small, credible result. It is not to solve end-to-end AV inference.

### Day 1: Geometry and Source Audit

- Read pinhole model, homography, vanishing points, distortion, reprojection error.
- Summarize OpenCV calibration, GeoCalib, AnyCalib, deep_vp, TLCalib, TrafficLab-3D.
- Create method comparison table.

### Day 2: Data and Frame Extraction

- Collect 1 to 3 fixed roadside clips.
- Extract frames.
- Record frame rate, resolution, scene type, road geometry, lighting.

### Day 3: Manual Homography

- Pick road-plane correspondences.
- Compute homography.
- Draw BEV grid and project points.
- Write failure notes.

### Day 4: GeoCalib and AnyCalib

- Run GeoCalib on sample frames if setup allows.
- Run AnyCalib or inspect setup if GPU/time is limited.
- Save predicted parameters and visualizations.

### Day 5: Traffic-Specific Method Review

- Inspect or run deep_vp.
- Read TLCalib in detail.
- Compare vehicle VP vs scene line VP assumptions.

### Day 6: Mini Comparison

Create a table:

| Method | Runs? | Input | Output | Manual Input | Traffic Fit | Main Failure |
|---|---|---|---|---|---|---|
| Manual homography | yes/no | frame + points | `H` | yes | high | depends on point accuracy |
| GeoCalib | yes/no | frame | `K`, gravity | no | medium | domain/generalization |
| AnyCalib | yes/no | frame | intrinsics/distortion | no | medium | no extrinsics |
| deep_vp | yes/no | traffic frames/video | VPs/calibration | maybe | high | setup/data assumptions |
| TrafficLab-3D | inspected/run | CCTV + map | digital twin pipeline | yes | high | staged/manual calibration |

### Day 7: Mentor Memo

Write a short memo with:

- what you learned
- which baselines ran
- screenshots or output tables
- where methods failed
- proposed next experiment
- how this connects to trajectory, reward, and AV-like inference

## 10. Four-to-Six Week Roadmap

| Phase | Time | Deliverable |
|---|---:|---|
| Foundations | Week 1 | Geometry notes, manual homography, first baseline comparison |
| Modern baselines | Week 2 | GeoCalib/AnyCalib/SOFI or Perspective Fields results on traffic frames |
| Traffic-specific calibration | Week 3 | deep_vp/TLCalib-style VP analysis and road-plane comparison |
| Temporal stability | Week 4 | Perturbation benchmark for vibration/drift and temporal smoothing baseline |
| Trajectory pipeline | Week 5 | Vehicle tracks projected to BEV/world coordinates with speed/feature table |
| Research proposal | Week 6 | Formal problem statement, metrics, datasets, baseline results, next model design |

## 11. Questions for Mentor or Lab

These questions should be asked before committing to a training-heavy direction:

1. Do we have actual lab roadside camera videos?
2. Do any cameras have ground-truth calibration, maps, LiDAR, radar, GPS, or surveyed points?
3. Are the cameras fixed, PTZ, wide-angle, fisheye, or standard pinhole-like?
4. Is the primary concern intrinsic drift, extrinsic perturbation, vibration, or all three?
5. Is the immediate target speed estimation, trajectory extraction, calibration recovery, or AV-like behavior inference?
6. Do we have known AV labels, or only unlabeled mixed traffic?
7. Should success be judged by reprojection error, speed error, trajectory error, BEV alignment, or downstream behavior metrics?
8. Are there privacy/data-access constraints for traffic videos?

## 12. Current Best Recommendation

Start with a disciplined baseline stack:

1. Manual road-plane homography.
2. GeoCalib on extracted frames.
3. AnyCalib on the same frames.
4. SOFI or Perspective Fields for horizon/up-vector validation.
5. deep_vp or a traffic VP baseline.
6. Compare all results using BEV visualization and speed/trajectory plausibility.
7. Build a temporal smoothing and drift benchmark.

The likely publishable or mentor-worthy research direction is:

```text
Sequence-based roadside calibration with temporally stable camera parameters
for robust world-coordinate vehicle trajectories and reward-aware traffic behavior analysis.
```

The downstream AV direction should be phrased carefully:

```text
Use calibrated trajectory and reward-like behavior features to infer AV-like behavior,
then validate with known labels or simulated AV baselines when available.
```

## 13. Source Index

### Core Geometry

- OpenCV calib3d module: https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html
- OpenCV camera calibration tutorial: https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html
- OpenCV homography tutorial: https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html

### Roadside / Traffic Calibration

- DeepCalib: https://github.com/alexvbogdan/DeepCalib
- deep_vp: https://github.com/kocurvik/deep_vp
- TLCalib / Automatic Roadside Camera Calibration with Transformers: https://www.mdpi.com/1424-8220/23/23/9527
- Toward Planet-Wide Traffic Camera Calibration: https://openaccess.thecvf.com/content/WACV2024/html/Vuong_Toward_Planet-Wide_Traffic_Camera_Calibration_WACV_2024_paper.html
- Automated Camera Calibration via Homography Estimation with GNNs: https://arxiv.org/abs/2311.02598
- TrafficLab-3D: https://github.com/duy-phamduc68/TrafficLab-3D
- Mobile Traffic Camera Calibration from Road Geometry: https://arxiv.org/abs/2605.11900

### Modern Deep Calibration

- Perspective Fields: https://arxiv.org/abs/2212.03239
- Perspective Fields code: https://github.com/jinlinyi/PerspectiveFields
- GeoCalib: https://github.com/cvg/GeoCalib
- GeoCalib paper: https://arxiv.org/abs/2409.06704
- MSCC: https://openaccess.thecvf.com/content/WACV2024/html/Song_MSCC_Multi-Scale_Transformers_for_Camera_Calibration_WACV_2024_paper.html
- SOFI: https://github.com/SebastianJanampa/SOFI
- Manhattan Deep Calib: https://github.com/panasonic-ai/manhattan-deep-calib
- DiffCalib: https://github.com/zjutcvg/DiffCalib
- DM-Calib: https://github.com/JunyuanDeng/DM-Calib
- AnyCalib: https://github.com/javrtg/AnyCalib
- CalibAnyView: https://arxiv.org/abs/2605.14615

### Datasets

- BrnoCompSpeed: https://github.com/JakubSochor/BrnoCompSpeed
- AI City Challenge: https://www.aicitychallenge.org/
- highD: https://levelxdata.com/highd-dataset/
- inD: https://levelxdata.com/ind-dataset/
- INTERACTION: https://interaction-dataset.com/
- DAIR-V2X: https://github.com/AIR-THU/DAIR-V2X
- Interstate-24 3D: https://arxiv.org/abs/2308.14833
- TUMTraf-V2X: https://tum-traffic-dataset.github.io/tumtraf-v2x/
- RCooper: https://arxiv.org/abs/2403.10145
- RCooper code/data: https://github.com/AIR-THU/DAIR-RCooper
- RoundaboutHD: https://github.com/siri-rouser/RoundaboutHD
- RESOLVE: https://arxiv.org/abs/2606.31895

### Reward / AV-Like Behavior

- Objective-aware Traffic Simulation via IRL: https://arxiv.org/abs/2105.09560
- DriveIRL: https://arxiv.org/abs/2206.03004
- GAIL: https://papers.nips.cc/paper/2016/hash/cc7e2b878868cbae992d1fb743995d8f-Abstract.html
- Are you a robot? Detecting Autonomous Vehicles from Behavior Analysis: https://arxiv.org/abs/2403.09571
