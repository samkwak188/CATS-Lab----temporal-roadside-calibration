# Loop 1G External Research Landscape

Date: 2026-07-05  
Status: external source refresh and decision analysis  
Scope: roadside camera calibration, temporal stability, repo reproduction, datasets, challenge reports, and downstream traffic behavior features

## Executive Finding

The strongest professional research path is a tiered evaluation stack, not a single end-to-end model claim.

```text
strict scene ingestion
-> manual road-plane homography and temporal drift metrics
-> GeoCalib / AnyCalib intrinsic and gravity baselines
-> traffic-specific VP or map/satellite homography baselines
-> multimodal roadside datasets when calibration ground truth is needed
-> speed, deceleration, TTC/THW, trajectory, and AV-like behavior analysis
```

The immediate empirical blocker remains unchanged: no real fixed-roadside video or approved public sample is registered. Until that exists, the defensible work is source verification, reproduction planning, synthetic sensitivity checks, and data-governance hardening.

## Source Verification Summary

| Source | Primary URL | Verified Observation | Use In This Project | Decision |
|---|---|---|---|---|
| GeoCalib | https://github.com/cvg/GeoCalib | Official ECCV 2024 repo. Provides inference code for single-image intrinsics and gravity, minimal package setup, camera models, partial calibration priors, and multi-image shared-intrinsics mode. Principal point is assumed at image center in the documented workflow. | First modern baseline on extracted frames. Compare temporal variance of focal length, gravity, horizon, and visual plausibility. | Run first after real frames exist and dependency install is approved. |
| AnyCalib | https://github.com/javrtg/AnyCalib and https://arxiv.org/abs/2503.12701 | Official ICCV 2025 repo/paper. Predicts rays / FoV fields and fits intrinsics for pinhole, radial, Kannala-Brandt, UCM, EUCM, and related models. Handles cropped or stretched images. | Best companion to GeoCalib for camera-model and distortion sensitivity. | Run second after GeoCalib on the same frames. |
| deep_vp | https://github.com/kocurvik/deep_vp and https://arxiv.org/abs/2103.11438 | Official ICANN 2021 traffic-camera calibration repo. Predicts vehicle-associated vanishing point heatmaps, with evaluation paths through BrnoCompSpeed and BrnoCarPark object detection and VP extraction scripts. | First traffic-specific baseline because it uses vehicle geometry rather than generic scene appearance. | Run preview/inference before full dataset evaluation. |
| TLCalib | https://www.mdpi.com/1424-8220/23/23/9527 | Roadside calibration paper using line segments, vehicle cues, optical flow, and transformer grouping into vanishing point clusters. No official repo is confirmed in this workspace. | Architecture blueprint for future sequence model using road lines plus vehicle motion cues. | Do not claim reproduction until code is found or a scoped reimplementation is planned. |
| TrafficLab-3D | https://github.com/duy-phamduc68/TrafficLab-3D | Official repo provides a CCTV-to-satellite digital-twin workflow with calibration stages: intrinsics/distortion, manual homography anchors, satellite overlay, and parallax handling. | Practical reference for map/satellite branch and downstream speed/orientation visualization. | Borrow workflow concepts; only run if map imagery exists. |
| BrnoCompSpeed | https://github.com/JakubSochor/BrnoCompSpeed | Official dataset-evaluation code. Dataset is large, access/download is nontrivial, and evaluation code is old Python 2. Result JSON schema includes camera calibration fields and road-plane vehicle positions. | Speed-estimation benchmark and deep_vp evaluation context. | Timebox; do not make it the first reproduction target. |
| Camera-to-satellite braking analysis | https://arxiv.org/abs/2601.17558 | 2026 paper connects fixed traffic-camera tracking and satellite homography to speed, deceleration, braking severity, and spatial safety analysis. | Strongest downstream bridge from calibration to reward/safety features. | Use as downstream target once homography is stable. |
| Mobile road-geometry calibration | https://arxiv.org/abs/2605.11900 | 2026 UAV traffic paper uses visible road geometry to build metric BEV tracks and reports sensitivity to far-field homography errors and planar-road assumptions. | Justifies near/far anchor separation and sensitivity scoring. | Use as failure-analysis reference. |
| CalibAnyView | https://arxiv.org/abs/2605.14615 | 2026 paper moves beyond single-view calibration using multiple views, dense perspective fields, and geometric optimization for intrinsics and gravity. Public code was not confirmed in this loop. | Supports the future temporal/multi-view research goal. | Track; do not depend on it for immediate reproduction. |
| TUMTraf-V2X | https://tum-traffic-dataset.github.io/tumtraf-v2x/ | Official dataset page for cooperative perception with roadside/onboard sensing and calibration context. | Candidate ground-truth-like multimodal validation source. | Use only after access, license, and storage plan are clear. |
| RCooper | https://github.com/AIR-THU/DAIR-RCooper | Official CVPR 2024 dataset repo. Data structure includes `calib/lidar2cam` and `calib/lidar2world` folders plus detection/tracking benchmark conversion tools. | Strong multimodal roadside source when camera-LiDAR calibration or multi-roadside tracking matters. | Defer until multimodal branch is selected. |
| RESOLVE | https://github.com/ASU-Suo-Lab/RESOLVE and https://arxiv.org/abs/2606.31895 | Official ECCV 2026 repo. Dataset registration is required. Repo documents synchronized cameras, multiple LiDAR resolutions, calibration text folders, detection, tracking, and cooperative perception benchmark code. | Latest roadside camera-LiDAR benchmark; useful for robustness under sensor-resolution shifts. | High-value future benchmark, but access and GPU requirements are nontrivial. |
| MamV2XCalib | https://github.com/zhuyaoye/MamV2XCalib and https://arxiv.org/abs/2507.23595 | Official repo/paper for V2X-based targetless infrastructure camera calibration using vehicle-side LiDAR and temporal state-space modeling. Evaluation references DAIR-V2X, V2X-Seq, and TUMTraf. | Relevant only if AV/V2X LiDAR passes near infrastructure cameras. | Separate sensor-assisted branch, not a monocular baseline. |
| UniCalib | https://github.com/han-15/UniCalib | Official WACV 2026 repo for targetless LiDAR-camera calibration using unified depth representations and probabilistic flow. Requires PyTorch/CUDA-style setup. | Cross-sensor calibration branch when LiDAR exists. | Defer until multimodal data exists. |
| SOFI | https://github.com/SebastianJanampa/SOFI | Official BMVC 2024 repo. Improves line-query transformer calibration and reports competitive inference speed on general horizon/line datasets. | Useful line-transformer comparator for horizon and VP structure. | Run after GeoCalib/AnyCalib if line-rich frames exist. |
| AI City Challenge 2026 | https://www.aicitychallenge.org/ | ECCV 2026 challenge has six tracks: multi-camera 3D perception, transportation safety captioning, anomalous transportation events, text-based ReID, generative traffic video forecasting, and cross-city object detection. Submission deadlines are in July 2026. | Current challenge trend source for traffic reasoning, safety, forecasting, and geographic generalization. | Track trends; not a camera-calibration ground truth source by itself. |

## Practical Method Stack

### Tier 0: Required Local Controls

These are mandatory before interpreting any deep model.

| Method | Required Inputs | Output | Gate |
|---|---|---|---|
| Scene-card validation | `data/scenes/<scene>.json` | strict source/license/privacy/checksum gate | must pass `--require-storage --strict` |
| Frame extraction | source video | frames, `manifest.csv`, `manifest.json`, frame hashes | manifest JSON must be preserved |
| Manual homography | 4+ non-collinear road-plane correspondences | `H_img_to_ground`, reprojection error, optional BEV image | annotation validator must pass |
| Temporal stability scoring | 2+ homography outputs | anchor displacement, p95/max drift, consecutive drift | use same anchors across methods |

### Tier 1: Immediate Deep Baselines

| Method | Why First | Expected Output | Risk |
|---|---|---|---|
| GeoCalib | runnable modern repo; estimates intrinsics plus gravity | camera model, focal/FoV proxy, gravity, horizon/grid visualization | dependency install; principal point assumption |
| AnyCalib | strongest camera-model/distortion companion | intrinsics for pinhole/radial/KB/UCM/EUCM family | intrinsic-only; no gravity/extrinsic by itself |
| deep_vp preview | traffic-specific vehicle VP evidence | VP heatmaps and calibration cues | pretrained/model/data setup |

### Tier 2: Contextual Baselines

| Branch | Trigger | Source |
|---|---|---|
| Map/satellite homography | satellite image or map alignment exists | TrafficLab-3D, braking analysis paper |
| Line transformer | line-rich urban scene exists | SOFI, TLCalib, MSCC, CTRL-C |
| Wide-angle/fisheye | distortion is visible or camera type indicates fisheye | AnyCalib, GeoCalib distorted mode, Manhattan Deep Calib |
| V2X/LiDAR | roadside LiDAR, vehicle LiDAR, or calibrated multimodal dataset exists | TUMTraf-V2X, RCooper, RESOLVE, MamV2XCalib, UniCalib |

## Decision Rules

1. Do not compare deep calibration methods before the same frame set has a manual homography baseline.
2. Do not treat intrinsic-only output as traffic-camera calibration unless it is paired with road-plane, VP, map, or pose evidence.
3. Do not use AI City Challenge results as calibration evidence unless the specific track includes calibration metadata or measured trajectories.
4. Do not claim metric speed without metric scale from surveyed points, map/satellite alignment, benchmark calibration, or ground-truth speed.
5. Do not claim AV identification without labels, fleet metadata, or controlled simulation. Use AV-like behavior language until labels exist.
6. Prefer temporal stability and downstream feature stability over one attractive single-frame visualization.

## Claim-To-Evidence Map

| Claim | Minimum Evidence |
|---|---|
| Scripts are ready | regression checks, compile check, provenance manifest |
| One-frame road geometry works | strict scene card, frame manifest, validated annotations, homography JSON, reprojection error, visual BEV review |
| Calibration is temporally stable | 2+ homographies from the same scene, shared anchors, drift metrics, failure note |
| Learned baseline improves geometry | same frames, local baseline, learned output, comparable geometry metric, runtime and failure notes |
| Calibration improves speed or braking | metric scale, detections/tracks, speed/deceleration metrics, sensitivity to homography perturbations |
| Method is research-contribution ready | comparison against manual homography, GeoCalib/AnyCalib, traffic VP or map branch, and a dataset with ground-truth-like validation |

## Next Experimental Branches

### If Real Lab Footage Arrives

1. Create `data/scenes/<scene>.json`.
2. Validate the scene card in strict mode.
3. Extract frames and preserve `manifest.json`.
4. Annotate one near-field and one far-field frame.
5. Compute manual homographies.
6. Score temporal stability.
7. Run GeoCalib on the same frames if dependency installation is approved.
8. Run AnyCalib on the same frames if GeoCalib results are available or if distortion is suspected.

### If A Public Sample Is Approved

1. Register the sample as a scene card with exact source URL, license, checksum, and allowed outputs.
2. Treat it as workflow validation unless it includes measured distances, calibration files, or speed ground truth.
3. Avoid mentor-facing quantitative claims beyond smoke tests and qualitative geometry.

### If No Footage Is Available

1. Continue source verification and repo readiness notes.
2. Build a small synthetic road-grid video fixture only for software validation.
3. Do not report real-world calibration progress.

## Recommended Future Goal

Use the next real-data loop to answer this narrow but meaningful question:

```text
On one fixed roadside scene, do manual homography, GeoCalib/AnyCalib intrinsics, and a traffic-specific VP baseline produce geometry that is stable enough for speed and deceleration features across time?
```

This goal is small enough to execute, but it preserves the larger research direction: temporal calibration quality should be judged by downstream movement and reward-relevant traffic features.
