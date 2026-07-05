# Evidence Ledger: Roadside Camera Calibration Research

Date started: 2026-07-04  
Last external verification: 2026-07-05  
Purpose: Track primary-source evidence, assumptions, implementation practicality, and next actions for the camera-calibration research loop.

## Evidence Standards

Use this ledger as the source-of-truth for what has actually been checked.

| Evidence Level | Meaning |
|---|---|
| A | Official code/repo and paper/project page inspected |
| B | Official paper or dataset page inspected, code not confirmed |
| C | Secondary mention only; do not rely on it for decisions |
| D | Hypothesis or inference; needs verification |

## Current Research Thesis

The research should prioritize temporally stable roadside calibration for downstream vehicle trajectory quality. The most defensible first contribution direction is not "predict every camera parameter from arbitrary video," but:

```text
fixed roadside video sequence
-> stable K / distortion / road-plane H_t / gravity or R_t
-> reliable BEV trajectories
-> movement and reward-relevant behavior features
-> AV-like behavior inference when labels or simulations exist
```

## Primary Source Inventory

### Geometry and Classical Baselines

| ID | Source | Venue / Type | Evidence | What It Proves | Research Decision |
|---|---|---|---:|---|---|
| G01 | OpenCV calib3d docs: https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html | Official docs | A | Pinhole projection, intrinsic/extrinsic separation, distortion models, `solvePnP`, reprojection concepts | Use as implementation baseline and notation anchor |
| G02 | OpenCV camera calibration tutorial: https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html | Official docs | A | Checkerboard calibration workflow for `K`, distortion, reprojection error | Use for learning and sanity-checking outputs |
| G03 | OpenCV homography tutorial: https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html | Official docs | A | Homography estimation and RANSAC concepts | Use as Loop 1 baseline for road-plane calibration |

### Traffic / Roadside Calibration

| ID | Source | Venue / Type | Evidence | What It Estimates | Key Assumptions | Implementation Decision |
|---|---|---|---:|---|---|---|
| T01 | DeepCalib repo: https://github.com/alexvbogdan/DeepCalib | GitHub | A | Focal length and distortion | General image/video; older stack | Historical only; timebox if attempted |
| T02 | deep_vp repo: https://github.com/kocurvik/deep_vp | GitHub / ICANN 2021 | A | Vehicle vanishing points, focal length, road-plane orientation | Vehicles expose dominant directions | Strong traffic-specific baseline after Loop 1 |
| T03 | Traffic Camera Calibration via Vehicle Vanishing Point Detection: https://arxiv.org/abs/2103.11438 | Paper | B | Vehicle VP pairs and calibration geometry | Vehicle observations, diamond-space VP representation | Read before running deep_vp |
| T04 | TLCalib / Automatic Roadside Camera Calibration with Transformers: https://www.mdpi.com/1424-8220/23/23/9527 | Sensors 2023 | B | Three vanishing points through transformer line grouping | Scene line segments plus vehicle optical flow/edges | Important architecture reference; no official repo confirmed |
| T05 | Toward Planet-Wide Traffic Camera Calibration: https://openaccess.thecvf.com/content/WACV2024/html/Vuong_Toward_Planet-Wide_Traffic_Camera_Calibration_WACV_2024_paper.html | WACV 2024 | B | Traffic camera calibration using street-level imagery and 3D reconstruction | Sufficient street-level imagery | Conceptual reference for scalable real-world traffic cameras |
| T06 | Homography Estimation with GNNs: https://arxiv.org/abs/2311.02598 | arXiv 2023 | B | Homography and derived extrinsic calibration | Intersection topology and synthetic BEV graph | Relevant if map/topology cues are available |
| T07 | TrafficLab-3D: https://github.com/duy-phamduc68/TrafficLab-3D | GitHub / report-linked project | A | CCTV-to-satellite projection, tracking, speed, digital-twin workflow | Manual/staged calibration with CCTV and map images | Useful workflow reference; not a pure automatic-calibration method |
| T08 | Mobile Traffic Camera Calibration from Road Geometry: https://arxiv.org/abs/2605.11900 | arXiv 2026 | B | Metric homography, BEV tracks, speed, heading, cuboids | Visible road geometry, mostly planar road | Use as road-geometry sensitivity reference |
| T09 | Autocamera Calibration for Traffic Surveillance Cameras with Wide Angle Lenses: https://arxiv.org/abs/2001.07243 | arXiv 2020 | B | Intrinsic and extrinsic calibration for wide-angle/thermal traffic cameras | Camera height, perpendicular vehicle motion | Relevant if lab cameras are fisheye/wide-angle |
| T10 | Monocular 3D Vehicle Detection Using Uncalibrated Traffic Cameras through Homography: https://arxiv.org/abs/2103.15293 | IROS-era paper | B | Homography-driven BEV vehicle position and pose | Road plane central; homography enough for task | Supports focusing on `H` for downstream 3D traffic objects |
| T11 | FARSEC: https://arxiv.org/abs/2309.14468 | arXiv 2023 | B | Real-time vehicle speed estimation from traffic cameras | Detection/tracking, depth-based road-segment length | Speed-estimation pipeline reference |
| T12 | Efficient Vision-based Vehicle Speed Estimation: https://arxiv.org/abs/2505.01203 | arXiv 2025 | B | Speed via 2D detections, 3D boxes, VP geometry | BrnoCompSpeed-style fixed traffic footage | Strong speed/downstream benchmark reference |
| T13 | Measuring Braking Behavior Using Vehicle Tracking and Camera-to-Satellite Homography Rectification: https://arxiv.org/abs/2601.17558 | VEHITS 2026 / arXiv | B | Homography-to-satellite rectification for speed, deceleration, braking severity, and safety analysis | Fixed traffic camera, satellite orthoimagery, object detections, robust homography | Strong bridge from calibration to reward/safety behavior features |
| T14 | Practical Roadside Multi-View Multi-Sensor Spatial Synchronization: https://arxiv.org/abs/2311.04231 | arXiv 2023 | B | Large-scale roadside multi-view/multi-sensor spatial synchronization | Geolocation cues and optimization; multi-sensor deployment | Useful if project expands from one camera to corridor/intersection networks |
| T15 | Homography Estimation in Complex Topological Scenes: https://arxiv.org/abs/2308.01086 | IEEE IV 2023 / arXiv | B | Recalibration by homography estimation for surveillance scenes affected by environmental conditions and small camera movements | Topological dictionary / STN framing | Supports synthetic drift and automated recalibration branch |

### Modern Monocular / Deep Calibration

| ID | Source | Venue / Type | Evidence | What It Estimates | Implementation Decision |
|---|---|---|---:|---|---|
| D01 | Perspective Fields paper: https://arxiv.org/abs/2212.03239 | CVPR 2023 | B | Dense up-vectors and latitude; calibration cues | Good diagnostic baseline |
| D02 | Perspective Fields repo: https://github.com/jinlinyi/PerspectiveFields | GitHub | A | Code/model for perspective fields | Run if GeoCalib setup is difficult |
| D03 | GeoCalib repo: https://github.com/cvg/GeoCalib | GitHub / ECCV 2024 | A | Intrinsics and gravity direction; batch/shared intrinsics support | First modern baseline to run |
| D04 | GeoCalib paper: https://arxiv.org/abs/2409.06704 | ECCV 2024 | B | Learned calibration with geometric optimization and uncertainty | Use for method details and metrics |
| D05 | AnyCalib repo: https://github.com/javrtg/AnyCalib | GitHub / ICCV 2025 | A | Model-agnostic intrinsics via dense rays/FoV fields | Second modern baseline; pair with GeoCalib |
| D06 | AnyCalib paper: https://arxiv.org/abs/2503.12701 | ICCV 2025 | B | Pinhole, Brown-Conrady, Kannala-Brandt, UCM/EUCM-style intrinsic fitting | Strong for distortion/intrinsics |
| D07 | SOFI repo: https://github.com/SebastianJanampa/SOFI | GitHub / BMVC 2024 | A | Zenith VP, horizon line, FoV, pitch/roll | Good line-transformer baseline if CUDA setup works |
| D08 | MSCC: https://openaccess.thecvf.com/content/WACV2024/html/Song_MSCC_Multi-Scale_Transformers_for_Camera_Calibration_WACV_2024_paper.html | WACV 2024 | B | Multi-scale transformer calibration from single image | Architecture reference; SOFI may be more runnable |
| D09 | Manhattan Deep Calib: https://github.com/panasonic-ai/manhattan-deep-calib | Project page / CVPR 2024 | B | Fisheye rotation/distortion under Manhattan-world assumption | Use only if cameras are fisheye/wide-angle |
| D10 | DiffCalib: https://github.com/zjutcvg/DiffCalib | GitHub / AAAI 2025 | A | Intrinsics via diffusion-based dense incident map | Heavy baseline; defer until GPU available |
| D11 | DM-Calib: https://github.com/JunyuanDeng/DM-Calib | GitHub / ICCV 2025 | A | Pinhole intrinsics via diffusion calibration | Heavy baseline; compare if time permits |
| D12 | WildCamera: https://github.com/ShngJZ/WildCamera | GitHub / NeurIPS 2023 | A | 4-DoF intrinsic calibration from monocular 3D priors | Useful intrinsic-only reference |
| D13 | CalibAnyView: https://arxiv.org/abs/2605.14615 | arXiv 2026 | B | Intrinsics and gravity for N >= 1 views | Track closely; no public code confirmed |
| D14 | Self-Supervised Camera Self-Calibration from Video: https://arxiv.org/abs/2112.03325 | arXiv 2021 | B | Per-sequence camera parameters from raw video | Important for video-learning framing, not traffic-specific |
| D15 | Inferring bias and uncertainty in camera calibration: https://arxiv.org/abs/2107.13484 | arXiv 2021 | B | Bias and uncertainty evaluation for camera calibration | Use simulation and uncertainty framing when comparing methods |
| D16 | CTRL-C: https://github.com/jwlee-vcl/CTRL-C | GitHub / ICCV 2021 | A | Line-transformer camera calibration with vanishing points, focal length/FoV, horizon-related outputs | Architecture reference; run only if line-transformer baseline is needed |

### Sensor-Assisted / Cross-Sensor Calibration

| ID | Source | Venue / Type | Evidence | What It Estimates | Implementation Decision |
|---|---|---|---:|---|---|
| S01 | MDPCalib: https://github.com/robot-learning-freiburg/MDPCalib | GitHub / IEEE RA-L 2024 | A | Targetless camera-LiDAR extrinsics from motion and deep correspondences | Defer unless LiDAR/ROS data is available; good engineering reference |
| S02 | RLCFormer: https://www.sciencedirect.com/science/article/pii/S2405844024145379 | Heliyon 2024 | B | Roadside LiDAR-camera calibration with transformer architecture | Architecture reference for roadside cross-sensor branch |
| S03 | MamV2XCalib: https://github.com/zhuyaoye/MamV2XCalib | GitHub / ICCV 2025 | A | Targetless infrastructure camera calibration with vehicle-side LiDAR and temporal state-space modeling | Use only if V2X/LiDAR data exists; checkpoint release still needs verification |
| S04 | UniCalib: https://github.com/han-15/UniCalib | GitHub / WACV 2026 | A | Targetless LiDAR-camera calibration via unified depth representations and probabilistic flow | Defer; requires depth generation and CUDA extension |

### Roadside / V2X Datasets and Challenge Sources

| ID | Source | Venue / Type | Evidence | What It Provides | Research Use |
|---|---|---|---:|---|---|
| V01 | BrnoCompSpeed: https://github.com/JakubSochor/BrnoCompSpeed | GitHub / dataset | A | Traffic speed benchmark context and calibration code | Speed-calibration sanity reference |
| V02 | highD: https://levelxdata.com/highd-dataset/ | Dataset site | A | Drone highway trajectories for 110,500 vehicles | Human-driver trajectory/reward baseline |
| V03 | inD: https://levelxdata.com/ind-dataset/ | Dataset site | A | Intersection trajectories | Behavior at intersections |
| V04 | INTERACTION: https://interaction-dataset.com/ | Dataset site | A | Interactive driving trajectories and maps | Prediction/reward modeling |
| V05 | DAIR-V2X: https://github.com/AIR-THU/DAIR-V2X | GitHub / dataset | A | Infrastructure/vehicle cooperative data | Calibrated roadside perception baseline |
| V06 | TUMTraf-V2X: https://tum-traffic-dataset.github.io/tumtraf-v2x/ | Dataset page / arXiv 2024 | A | Roadside/onboard camera-LiDAR, track IDs, GPS/IMU, HD maps | Strong calibrated V2X evaluation source |
| V07 | RCooper: https://github.com/AIR-THU/DAIR-RCooper | GitHub / CVPR 2024 | A | Multi-roadside data, `calib/lidar2cam`, `lidar2world` folders, detection/tracking | Useful for multimodal calibration and tracking |
| V08 | RESOLVE: https://github.com/ASU-Suo-Lab/RESOLVE | GitHub / ECCV 2026 | A | Roadside camera-LiDAR benchmark code and dataset registration | Latest multimodal roadside benchmark |
| V09 | Interstate-24 3D: https://arxiv.org/abs/2308.14833 | arXiv 2023 | B | Multi-camera highway 3D boxes and continuous trajectories | Direct roadside tracking/trajectory reference |
| V10 | RoundaboutHD: https://github.com/siri-rouser/RoundaboutHD | GitHub / dataset | A | 4K multi-camera roundabout tracking, camera modeling | Nonlinear road motion benchmark |
| V11 | AI City Challenge: https://www.aicitychallenge.org/ | Workshop/challenge site | A | Real-world transportation video challenge tracks | Track for current benchmark tasks |
| V12 | DriveX 2026 TUMTraf paper: https://arxiv.org/abs/2606.12981 | Challenge report paper | B | BEV camera-LiDAR fusion on TUMTraf V2X, plus leakage caution | Useful warning about benchmark split validation |
| V13 | CityFlow: https://arxiv.org/abs/1903.09254 | arXiv / dataset paper | B | Multi-camera traffic videos, identities, boxes, and calibration information | Tracking context, not first calibration sample |
| V14 | RoundaboutHD Bath archive: https://researchdata.bath.ac.uk/1574/ | Institutional data archive | A | Public archive record, 8GB dataset file entry, DOI, version, data collection notes | Access-review evidence for RoundaboutHD |
| V15 | Bath archive license protocol: https://researchdata.bath.ac.uk/protocols/licences/ | Institutional policy page | A | Archive-supported license semantics and reuse guidance | License-review context, not project approval by itself |

### Reward / AV-Like Behavior

| ID | Source | Venue / Type | Evidence | What It Supports | Research Use |
|---|---|---|---:|---|---|
| R01 | Objective-aware Traffic Simulation via IRL: https://arxiv.org/abs/2105.09560 | IJCAI 2021 | B | Traffic trajectories can be imitated while recovering reward/objective signals | Reward-model formulation |
| R02 | DriveIRL: https://arxiv.org/abs/2206.03004 | arXiv 2022 | B | MaxEnt IRL trajectory scoring in real urban driving | Reward features and trajectory scoring |
| R03 | GAIL: https://papers.nips.cc/paper/2016/hash/cc7e2b878868cbae992d1fb743995d8f-Abstract.html | NeurIPS 2016 | B | Imitation learning as adversarial policy matching | Stronger downstream baseline after feature model |
| R04 | Are you a robot? https://arxiv.org/abs/2403.09571 | arXiv 2024/2025 rev. | B | AV detection from behavior analysis | Justifies AV-like framing, but labels/confounds remain critical |

## First-Pass Priority Ranking

| Priority | Item | Reason |
|---:|---|---|
| 1 | Manual homography baseline | Necessary before any deep method is meaningful |
| 2 | GeoCalib | Runnable, modern, estimates intrinsics + gravity |
| 3 | AnyCalib | Strong intrinsic/distortion baseline |
| 4 | deep_vp | Traffic-specific VP calibration |
| 5 | TUMTraf-V2X / RCooper / RESOLVE | Strongest ground-truth sources if moving to multimodal validation |
| 6 | Reward/AV-like feature model | Only after world-coordinate trajectories are stable |

## Loop 1G External Verification Addendum

Date: 2026-07-05  
Artifact: `research/loop_1g_external_research_landscape.md`

| Finding | Primary Evidence | Decision Update |
|---|---|---|
| GeoCalib remains the first modern baseline because the official repo provides inference setup, camera-model options, partial calibration priors, and multi-image shared-intrinsics mode. | https://github.com/cvg/GeoCalib | Run after a strict-registered frame set exists. |
| AnyCalib remains the strongest second baseline for intrinsics and distortion because it fits multiple camera models from dense ray/FoV predictions. | https://github.com/javrtg/AnyCalib and https://arxiv.org/abs/2503.12701 | Run on the same frames as GeoCalib, especially if cropping, stretching, or distortion is suspected. |
| deep_vp is the first traffic-specific repo because it estimates vehicle-associated vanishing points and includes BrnoCompSpeed/BrnoCarPark evaluation paths. | https://github.com/kocurvik/deep_vp and https://arxiv.org/abs/2103.11438 | Try preview/inference before full dataset evaluation. |
| BrnoCompSpeed is valuable but not lightweight: the official repo describes a large dataset, old Python 2 evaluation code, and a calibration-aware result schema. | https://github.com/JakubSochor/BrnoCompSpeed | Timebox; do not block the first real-scene loop on full Brno reproduction. |
| TrafficLab-3D is a practical CCTV-to-satellite workflow reference with staged intrinsics, distortion, homography, and parallax calibration. | https://github.com/duy-phamduc68/TrafficLab-3D | Use when map/satellite imagery exists; treat as workflow reference, not fully automatic calibration. |
| RESOLVE is the newest high-value roadside multimodal benchmark located in this loop, with registration-required data, camera/LiDAR synchronization, calibration text folders, detection, tracking, and cooperative perception code. | https://github.com/ASU-Suo-Lab/RESOLVE and https://arxiv.org/abs/2606.31895 | Add to multimodal validation branch; access and GPU requirements must be planned. |
| RCooper exposes roadside cooperative data with `calib/lidar2cam` and `calib/lidar2world` folders. | https://github.com/AIR-THU/DAIR-RCooper | Use for cross-sensor validation if multimodal branch is selected. |
| AI City Challenge 2026 is useful for current traffic-video trends, but it is not a calibration ground-truth source by itself. | https://www.aicitychallenge.org/ | Track for safety, anomaly, forecasting, and cross-city generalization trends only. |
| CalibAnyView supports the future multi-view/temporal calibration direction, but no public code was confirmed in this loop. | https://arxiv.org/abs/2605.14615 | Track; do not make immediate reproduction depend on it. |
| Camera-to-satellite braking analysis is the strongest downstream bridge from homography to reward/safety features. | https://arxiv.org/abs/2601.17558 | After stable homography, measure speed/deceleration sensitivity. |

## Loop 1I Claim-Control Addendum

Date: 2026-07-05  
Artifact: `research/claim_evidence_rubric.md`

The workspace now separates source/readiness, smoke-test, scene-ingestion, single-frame geometry, temporal stability, learned-baseline comparison, metric traffic analytics, research-contribution, and AV-like inference claims.

Current project status under the rubric:

| Area | Level | Evidence |
|---|---:|---|
| external source research | 0 | source URLs and decisions in this ledger plus `research/loop_1g_external_research_landscape.md` |
| local tool scaffold | 1 | regression checks, compile checks, synthetic/template outputs, run manifests |
| real scene ingestion | not achieved | no strict-registered real scene |
| real geometry/stability/analytics | not achieved | no real fixed-roadside footage, measured scale, or real tracks |

## Loop 1K Source-Inspection Attempt Addendum

Date: 2026-07-05  
Artifact: `research/loop_1k_source_inspection_attempts.md`

Validated Level 0 repo-attempt notes now exist for the first three external baselines:

| Method | Evidence IDs | Attempt Note | Current Evidence Status | Missing for Local Attempt |
|---|---|---|---|---|
| GeoCalib | D03, D04 | `research/results/geocalib_attempt_20260705.md` | official source and paper inspected; validator passes with explicit non-run warnings | clone, commit hash, environment, checkpoint hash, strict frame set, output |
| AnyCalib | D05, D06 | `research/results/anycalib_attempt_20260705.md` | official source and paper inspected; validator passes with explicit non-run warnings | clone, commit hash, environment, checkpoint hash, strict frame set, output |
| deep_vp | T02, T03 | `research/results/deep_vp_attempt_20260705.md` | official source and paper inspected; validator passes with explicit non-run warnings | clone, commit hash, pretrained model hash, approved traffic clip or frame folder, output |

These notes are intentionally not reproduction evidence. They establish the exact wording, blockers, and next artifacts needed before the methods can move from source-inspected to locally attempted.

## Loop 1L External Baseline Run-Planning Addendum

Date: 2026-07-05  
Artifact: `research/loop_1l_external_baseline_run_planning.md`

The first-wave external baselines now have a generated run-plan contract:

| Method | Method ID | Config Evidence | Planning Status | Claim Limit |
|---|---|---|---|---|
| GeoCalib | `geocalib` | `data/external_baselines/first_wave_baselines.json` | run-plan generator and dry-run path regression-tested | no local reproduction claim |
| AnyCalib | `anycalib` | `data/external_baselines/first_wave_baselines.json` | run-plan generator and dry-run path regression-tested | no local reproduction claim |
| deep_vp | `deep_vp` | `data/external_baselines/first_wave_baselines.json` | run-plan generator and dry-run path regression-tested | no local reproduction claim |

This addendum upgrades the external baseline lane from source notes only to source notes plus pre-execution run contracts. It still does not provide empirical calibration evidence because no real or approved public fixed-roadside scene is registered.

## Loop 1M Scene Readiness Intake Addendum

Date: 2026-07-05  
Artifact: `research/loop_1m_scene_readiness_intake.md`

The workspace now has a consolidated scene-readiness report generator:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/build_scene_readiness_report.py` | regression-tested local readiness/intake tool | Level 1 until applied to real data |
| readiness report JSON/Markdown | future per-scene intake evidence | depends on included artifacts |
| homography annotations in readiness report | annotation readiness only | no Level 3 claim without homography output |

The readiness report is now required after scene-card validation and frame extraction. It reports the maximum defensible claim level and missing artifacts for the next level.

## Loop 1N Visual Review Gate Addendum

Date: 2026-07-05  
Artifact: `research/visual_review_contract.md`

The workspace now has a validated visual-review note contract:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/validate_visual_review_note.py` | regression-tested local validation tool | Level 1 until applied to real artifacts |
| `data/visual_reviews/visual_review.valid.example.md` | valid structural fixture | synthetic/template evidence only |
| visual-review note under `research/results/` | future companion evidence for geometry/overlay claims | cannot replace numeric validation |

Visual review is now required before mentor-facing geometry claims. It records BEV/overlay plausibility, horizon/gravity plausibility, near/far-field behavior, distortion/cropping notes, traffic-cue plausibility, quantitative cross-checks, failure modes, and reviewer signoff.

## Loop 1O Mentor Handoff Packet Addendum

Date: 2026-07-05  
Artifact: `research/handoff_packet_contract.md`

The workspace now has a generated scene handoff packet:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/build_handoff_packet.py` | regression-tested local packet/index generator | Level 1 until applied to real artifacts |
| handoff packet JSON/Markdown | future mentor-facing artifact index | inherits claim ceiling from readiness report |

The handoff packet records artifact hashes, readiness claim ceiling, visual-review decision, missing core artifacts, and recommended next actions. It is an index, not a substitute for validators or output-level evidence.

## Loop 1P Public Sample Intake Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1p_public_sample_intake_decision.md`, `data/public_samples/public_sample_candidates.json`, `research/results/public_sample_intake_decision_20260705.md`

The workspace now has a scored public-sample intake gate:

| Candidate | Evidence IDs | Current Decision | Blockers Before Use |
|---|---|---|---|
| Lab-provided roadside video | internal | Priority 0 if approved because it is the target domain. | data-owner approval, privacy terms, storage path, checksum, calibration/scale status |
| RoundaboutHD | V10 | First public fallback for scene-card, frame extraction, camera-model inspection, tracking/geometry smoke tests, and handoff workflow. | license and redistribution review |
| BrnoCompSpeed | V01 | Later speed/calibration benchmark after first-scene workflow works. | license, access, storage, Python 2 evaluation conversion |
| Interstate-24 3D | V09 | Later multi-camera trajectory benchmark. | license and storage |
| TUMTraf-V2X / RCooper | V06, V07 | Multimodal branch only. | scope decision, storage, license |
| CityFlow / AI City sources | V11, V13 | Tracking/challenge context, not first calibration ground truth. | calibration metadata, license, track-specific terms |

This addendum remains Level 0 source evidence plus Level 1 local tooling evidence. It does not upgrade empirical calibration status because no public or lab scene has been approved, registered, or processed.

## Loop 1Q Public Access Review Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1q_public_access_review_gate.md`, `research/access_review_contract.md`, `research/results/roundabouthd_access_review_20260705.md`

The workspace now has a validated access-review gate between public-sample ranking and scene-card registration:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/validate_access_review_note.py` | regression-tested local governance validator | Level 1 tooling only |
| `data/access_reviews/access_review.valid.example.md` | valid conditional fixture | structural evidence only |
| `research/results/roundabouthd_access_review_20260705.md` | source-backed RoundaboutHD access review | Level 0 source/access evidence |

RoundaboutHD status after Loop 1Q:

| Item | Status |
|---|---|
| official repository | verified |
| arXiv paper | verified |
| Bath archive record and DOI | verified |
| dataset size | 8GB according to the archive record |
| license/access decision | conditional |
| download allowed | no |
| scene card allowed | no |
| frame extraction allowed | no |
| screenshots/derived visual display allowed | no |

The access-review note passes normal structural validation and intentionally fails `--require-approved`. This is the desired state until mentor/data-steward approval resolves license scope, video reuse, screenshot sharing, privacy handling, and storage path.

## Loop 1R Scene Intake Bundle Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1r_scene_intake_bundle_gate.md`, `research/scene_intake_bundle_contract.md`, `scripts/validate_scene_intake_bundle.py`

The workspace now has a validated full-bundle gate for future real scenes:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/validate_scene_intake_bundle.py` | regression-tested local validator | Level 1 tooling only |
| generated synthetic bundle fixture in regression | approved synthetic access, strict scene card, frame manifest, readiness report, handoff packet | synthetic/tooling evidence only |
| blocked RoundaboutHD bundle regression | confirms conditional access review blocks ingestion | governance evidence only |

The bundle validator requires approved access review, strict scene card, hashed frame manifest, readiness report consistency, and optional handoff readiness. It does not upgrade empirical status because no real scene has been approved or registered.

## Loop 1S Access Approval Request Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1s_access_approval_request_packet.md`, `research/access_approval_request_contract.md`, `research/results/roundabouthd_approval_request_20260705.md`

The workspace now has a generated approval request packet for RoundaboutHD:

| Item | Status |
|---|---|
| approval packet | generated and regression-tested |
| packet status | `needs_decision` |
| decisions requested | download, scene card, frame extraction, screenshots/overlays, redistribution, license scope, privacy, storage/retention, citation |
| data approval | not achieved |
| ingestion permission | not achieved |

The packet is a question list for mentor/data-steward review. It does not authorize data use. Approval must be written back into the access review and validated with `scripts/validate_access_review_note.py --require-approved`.

## Loop 1T Scene Card Generation Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1t_scene_card_generation_gate.md`, `research/scene_card_generation_contract.md`, `scripts/build_scene_card_from_access_review.py`

The workspace now has a post-approval scene-card generator:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/build_scene_card_from_access_review.py` | regression-tested local generator | Level 1 tooling only |
| strict-ready synthetic generated scene card in regression | generated from synthetic approved access review and source file | synthetic/tooling evidence only |
| blocked RoundaboutHD generator call in regression | confirms conditional access review cannot produce a scene card | governance evidence only |

No real scene card has been generated because no access review currently passes `--require-approved`.

## Loop 1U Post-Approval Scene Workflow Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1u_post_approval_scene_workflow.md`, `research/post_approval_scene_workflow_contract.md`, `scripts/plan_post_approval_scene_workflow.py`, `research/results/roundabouthd_post_approval_workflow_plan_20260705.md`

The workspace now has a post-approval workflow planner:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/plan_post_approval_scene_workflow.py` | regression-tested local planner | Level 1 tooling only |
| approved synthetic workflow plan in regression | proves command ordering and gating under approved access | synthetic/tooling evidence only |
| `research/results/roundabouthd_post_approval_workflow_plan_20260705.md` | generated blocked plan for current RoundaboutHD state | governance evidence only |

The planner writes the ordered command sequence from approved access review through scene-intake bundle validation and execution manifest recording. It does not execute ingestion and does not create empirical scene evidence by itself.

## Loop 1V External Source Evidence Index Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1v_external_source_evidence_index.md`, `data/external_sources/calibration_source_registry.json`, `scripts/build_external_source_index.py`, `research/results/external_source_index_20260705.md`

The workspace now has a structured external-source index:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `data/external_sources/calibration_source_registry.json` | primary-source-backed source registry | Level 0 source evidence |
| `scripts/build_external_source_index.py` | regression-tested local source-index generator | Level 1 tooling only |
| `research/results/external_source_index_20260705.md` | generated source decision report covering 12 sources | Level 0 source evidence |
| broken-registry regression fixture | confirms source schema failures are caught | tooling evidence only |

The source index makes the current first-wave external order explicit: GeoCalib, AnyCalib, then deep_vp preview. It also records RoundaboutHD as blocked until access approval and records AI City Challenge 2026 as watchlist-only.

This index does not prove local reproduction. A method can move from source indexed to attempted only after local execution, run manifest, output artifacts, and a validated repo attempt note exist.

## Loop 1W First-Wave Baseline Readiness Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1w_first_wave_readiness_packets.md`, `scripts/build_first_wave_readiness_packets.py`, `research/results/first_wave_baseline_readiness_20260705.md`

The workspace now has method-level readiness packets for first-wave external baselines:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/build_first_wave_readiness_packets.py` | regression-tested local packet generator | Level 1 tooling only |
| `research/results/first_wave_baseline_readiness_20260705.md` | generated readiness packets for GeoCalib, AnyCalib, and deep_vp | Level 0 planning evidence |
| broken baseline-config regression fixture | confirms missing required method fields are caught | tooling evidence only |

The readiness packets record minimum output requirements before any repo attempt can claim reproduction. Current execution status remains `blocked_until_scene_and_install` for all three methods because no approved real scene and no dependency-install approval exist.

This does not change empirical status. It prevents source-index evidence from being confused with a local method run.

## Loop 1X Repo Attempt Packet Gate Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1x_repo_attempt_packet_gate.md`, `research/repo_attempt_packet_contract.md`, `scripts/build_repo_attempt_packet.py`, `scripts/validate_repo_attempt_packet.py`

The workspace now has a machine-readable repo-attempt packet gate for first-wave external baselines:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/build_repo_attempt_packet.py` | regression-tested local packet builder | Level 1 tooling only |
| `scripts/validate_repo_attempt_packet.py` | regression-tested readiness and completion validator | Level 1 tooling only |
| `research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.md` | generated GeoCalib template packet | Level 0 planning evidence |
| `research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.md` | generated AnyCalib template packet | Level 0 planning evidence |
| `research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.md` | generated deep_vp template packet | Level 0 planning evidence |

The generated packets bind each method to the readiness JSON hash and define the artifacts required for a completed attempt: scene-intake bundle, strict scene card, frame manifest, run plan, output JSON, frame list, run manifest, install approval, filled method-specific fields, satisfied minimum output requirements, and a Markdown attempt note that passes `--require-output`.

Current packet status is `template_ready` for all three methods. This is correct because no approved scene, dependency installation, or output-producing method run exists.

## Loop 1Y Comparison Readiness Gate Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1y_comparison_readiness_gate.md`, `research/comparison_readiness_contract.md`, `scripts/build_comparison_readiness_report.py`, `scripts/validate_comparison_readiness_report.py`, `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md`

The workspace now has a Level 5 comparison-readiness gate:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/build_comparison_readiness_report.py` | regression-tested local report builder | Level 1 tooling only |
| `scripts/validate_comparison_readiness_report.py` | regression-tested structural and hard-gate validator | Level 1 tooling only |
| `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md` | generated blocked report for current RoundaboutHD candidate | Level 0 planning evidence |
| synthetic complete comparison fixture in regression | proves the hard gate can pass when all required artifacts exist | synthetic/tooling evidence only |

The report requires scene evidence, validated homography annotations, local homography result, visual review, temporal stability, downstream sensitivity, completed repo-attempt packets, same-frame manifest agreement, and comparison summary before learned-baseline comparison wording is allowed.

Current comparison status is `blocked_missing_scene_evidence`. No external method output may be compared, ranked, or used in mentor-facing comparison claims yet.

## Loop 1Z Paper Evaluation Matrix Addendum

Date: 2026-07-05  
Artifacts: `research/loop_1z_paper_evaluation_matrix.md`, `research/paper_evaluation_matrix_contract.md`, `scripts/build_paper_evaluation_matrix.py`, `scripts/validate_paper_evaluation_matrix.py`, `research/results/paper_evaluation_matrix_20260705.md`

The workspace now has a paper-facing evaluation matrix:

| Artifact | Evidence Status | Claim Limit |
|---|---|---|
| `scripts/build_paper_evaluation_matrix.py` | regression-tested local matrix builder | Level 1 tooling only |
| `scripts/validate_paper_evaluation_matrix.py` | regression-tested wording and consistency validator | Level 1 tooling only |
| `research/results/paper_evaluation_matrix_20260705.md` | generated paper section/table/plot/metric/wording checklist | paper planning evidence only |

Current matrix status:

| Item | Status |
|---|---|
| matrix status | `ready_for_planning` |
| maximum reportable claim level | `1` |
| empirical real-scene claims allowed | `false` |
| ready levels | 0 and 1 |
| blocked levels | 2 through 8 |

The matrix maps every claim level to required artifacts, tables, figures or plots, metrics, validators, source anchors, allowed wording, and forbidden wording. It should be used before drafting paper-facing results so the report cannot exceed the current evidence.

This does not change empirical status. It explicitly records that the current workspace supports source-backed planning and local tooling/synthetic-fixture readiness only.

## Open Verification Tasks

- Confirm whether lab has actual roadside videos and ground-truth calibration.
- Confirm whether cameras are pinhole-like, fisheye, wide-angle, PTZ, or subject to zoom.
- Confirm whether AV labels exist. Without labels, use AV-like behavior only.
- Try installing/running GeoCalib on 5 extracted traffic frames.
- Try installing/running AnyCalib on the same frames.
- Decide whether to run deep_vp directly or reproduce a simpler VP baseline first.
- After each first-wave external run, require a completed repo-attempt packet that passes `scripts/validate_repo_attempt_packet.py --require-complete`.
- Before comparing any first-wave external output, require `scripts/validate_comparison_readiness_report.py --require-comparison`.
- Before paper-facing claim wording, table lists, or figure lists are finalized, require `scripts/validate_paper_evaluation_matrix.py` on the current paper evaluation matrix.
- Refresh `research/results/external_source_index_<YYYYMMDD>.md` before changing first-wave baseline order.
- Regenerate `research/results/first_wave_baseline_readiness_<YYYYMMDD>.md` after source-index or baseline-config changes.
- Apply `scripts/score_homography_stability.py` once two or more real homography outputs exist.
- If no lab video is available, resolve the conditional RoundaboutHD access review and require `scripts/validate_access_review_note.py --require-approved` before downloading any public traffic sample or creating a scene card.
- After access approval and scene registration, require `scripts/validate_scene_intake_bundle.py --require-handoff` before mentor-facing scene review or learned-baseline runs.
- Use `research/results/roundabouthd_approval_request_20260705.md` to obtain the missing mentor/data-steward decisions before changing RoundaboutHD from conditional to approved.
- After approval and source storage, generate `scripts/plan_post_approval_scene_workflow.py` with `workflow_status=ready_to_execute`, then execute the planned sequence in order.
