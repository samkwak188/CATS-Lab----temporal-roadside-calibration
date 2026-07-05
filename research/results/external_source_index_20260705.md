# External Source Evidence Index

Date: 2026-07-05
Registry version: 2026-07-05
Registry checked date: 2026-07-05
Validation status: ready

## Scope

camera calibration, roadside traffic video, cooperative perception datasets, and challenge sources for the CATS lab calibration research workflow

## Summary

- Sources indexed: 12
- First-wave sources: geocalib, anycalib, deep_vp
- Currently blocked sources: roundabouthd

## Highest Readiness

| Source | Score |
|---|---:|
| AnyCalib | 20 |
| GeoCalib | 20 |
| deep_vp | 17 |
| Camera and LiDAR BEV Fusion for Cooperative 3D Object Detection on TUMTraf V2X | 17 |
| RoundaboutHD | 17 |

## Decision Bands

### run_first_after_real_frames

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| GeoCalib | single_image_intrinsics_gravity | 20 | setup=medium; data=low | First modern deep baseline after approved frame extraction. |

### run_second_after_geocalib

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| AnyCalib | model_agnostic_intrinsics | 20 | setup=medium; data=low | Companion to GeoCalib for intrinsic and distortion sensitivity. |

### run_preview_after_intrinsics_baselines

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| deep_vp | traffic_specific_vanishing_points | 17 | setup=medium_high; data=medium | First traffic-specific baseline because vehicles provide camera geometry cues. |

### use_if_map_alignment_exists

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| TrafficLab-3D | cctv_to_satellite_workflow | 15 | setup=medium; data=medium | Practical map/satellite branch reference and downstream visualization reference. |

### blocked_until_access_approval

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| RoundaboutHD | public_multicamera_traffic_dataset | 17 | setup=medium; data=high | First public fallback after access approval because it has fixed cameras and geo-mapping artifacts. |

### defer_until_line_branch

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| SOFI | line_transformer_calibration | 11 | setup=high; data=medium | Line-transformer comparator after simpler baselines, especially for line-rich urban scenes. |

### defer_to_multimodal_branch

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| RCooper | roadside_cooperative_perception_dataset | 15 | setup=high; data=medium | Roadside multimodal branch when camera-LiDAR calibration or cooperative perception becomes in scope. |
| TUMTraf-V2X | roadside_cooperative_perception_dataset | 14 | setup=high; data=medium | Later multimodal validation branch for ground-truth-like infrastructure perception. |

### watch_and_defer

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| RESOLVE | multi_resolution_multimodal_dataset | 13 | setup=high; data=high | High-value future multimodal benchmark for robustness to sensor-resolution shifts. |

### watchlist_only

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| AI City Challenge 2026 | conference_challenge_watchlist | 14 | setup=medium; data=medium | Challenge and trend source for traffic reasoning, Sim2Real, safety, forecasting, and cross-city generalization. |

### use_as_validation_warning

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| Camera and LiDAR BEV Fusion for Cooperative 3D Object Detection on TUMTraf V2X | challenge_report_validation_caution | 17 | setup=low; data=low | Validation-design caution for any benchmark or challenge result used in claims. |

### track_not_first_wave

| Source | Category | Score | Risk | Project Use |
|---|---|---:|---|---|
| CalibAnyView | multi_view_video_calibration | 8 | setup=unknown; data=unknown | Future research direction for sequence or multi-view calibration. |

## Source Records

### GeoCalib

- ID: geocalib
- Venue/context: ECCV 2024
- Decision: run_first_after_real_frames
- Claim boundary: Intrinsics and gravity evidence only unless paired with road-plane homography, pose, map, or metric-scale evidence.
- Preconditions: strict scene card, frame manifest, dependency install approval, run manifest, repo attempt note
- Sources: https://github.com/cvg/GeoCalib, https://arxiv.org/abs/2409.06704
- Verified observations:
  - Official repository provides inference, evaluation, and training code.
  - Method estimates intrinsics and gravity direction from a single image.
  - Repository documents pinhole, simple radial, radial, and simple divisional camera models.
  - Repository documents multi-image calibration with shared intrinsics.

### AnyCalib

- ID: anycalib
- Venue/context: ICCV 2025
- Decision: run_second_after_geocalib
- Claim boundary: Intrinsic and distortion evidence only unless paired with extrinsic, road-plane, map, or metric-scale evidence.
- Preconditions: strict scene card, frame manifest, dependency install approval, selected camera model, run manifest, repo attempt note
- Sources: https://github.com/javrtg/AnyCalib, https://arxiv.org/abs/2503.12701
- Verified observations:
  - Official repository provides a single-image camera-calibration implementation.
  - Paper reports model-agnostic intrinsic calibration via ray or field prediction.
  - Repository documents pinhole, radial, Kannala-Brandt, UCM, EUCM, and division camera models.
  - Paper explicitly addresses cropped and stretched images.

### deep_vp

- ID: deep_vp
- Venue/context: ICANN 2021
- Decision: run_preview_after_intrinsics_baselines
- Claim boundary: Traffic VP evidence only until outputs are compared against manual homography and visual review on the same scene.
- Preconditions: traffic frames with vehicles, strict scene card, frame manifest, model source and hash, repo attempt note
- Sources: https://github.com/kocurvik/deep_vp, https://arxiv.org/abs/2103.11438
- Verified observations:
  - Official repository contains code for traffic camera calibration via vehicle vanishing point detection.
  - Paper estimates focal length and road-plane orientation from vehicle-associated vanishing point pairs.
  - Repository evaluation path references BrnoCompSpeed, BrnoCarPark, object detection, vanishing point extraction, and calibration extraction.

### TrafficLab-3D

- ID: trafficlab3d
- Venue/context: open-source CCTV digital twin project
- Decision: use_if_map_alignment_exists
- Claim boundary: Workflow reference only unless a map-aligned local scene is available and the tool is run with manifests.
- Preconditions: approved scene, satellite or map image, manual anchor points, visual review, run manifest
- Sources: https://github.com/duy-phamduc68/TrafficLab-3D
- Verified observations:
  - Repository targets mp4 CCTV footage and Google Maps location input.
  - Workflow includes intrinsics, Brown-Conrady distortion, manual homography anchors, satellite overlay, parallax handling, speed, orientation, and visualization.
  - Repository states the current project is a proof-of-concept prototype.

### RoundaboutHD

- ID: roundabouthd
- Venue/context: public dataset for multi-camera vehicle tracking
- Decision: blocked_until_access_approval
- Claim boundary: Source and access evidence only until license, storage, privacy, and approval decisions are signed off.
- Preconditions: access review passes require-approved, approved storage path, post-approval workflow plan, strict scene card, frame manifest
- Sources: https://github.com/siri-rouser/RoundaboutHD, https://researchdata.bath.ac.uk/1574/
- Verified observations:
  - Repository describes a high-resolution multi-camera vehicle tracking dataset in a real roundabout scenario.
  - Repository describes four non-overlapping 4K cameras at 15 FPS, with 10 minutes per camera.
  - Repository lists detection, single-camera tracking, geo-mapping, video, ReID subset, multi-camera ground truth, and vehicle statistics content.
  - Bath Research Data Archive hosts the dataset record.

### SOFI

- ID: sofi
- Venue/context: BMVC 2024
- Decision: defer_until_line_branch
- Claim boundary: Architecture and comparator evidence only until installed and run locally on the same frame set.
- Preconditions: line-rich frames, GPU or CUDA-capable setup, dependency install approval, validated repo attempt note
- Sources: https://github.com/SebastianJanampa/SOFI
- Verified observations:
  - Official repository describes a multi-scale deformable transformer for camera calibration with enhanced line queries.
  - Installation requires PyTorch, requirements installation, and CUDA operator compilation.
  - Repository references GSV, HLW, and Holicity style datasets for training and testing.

### RCooper

- ID: rcooper
- Venue/context: CVPR 2024
- Decision: defer_to_multimodal_branch
- Claim boundary: Ground-truth-like validation source only after data access and calibration-file inspection.
- Preconditions: multimodal scope decision, license review, storage plan, calibration file audit, access review
- Sources: https://github.com/AIR-THU/DAIR-RCooper, https://openaccess.thecvf.com/content/CVPR2024/html/Hao_RCooper_A_Real-world_Large-scale_Dataset_for_Roadside_Cooperative_Perception_CVPR_2024_paper.html
- Verified observations:
  - Official repository identifies RCooper as a real-world large-scale roadside cooperative perception dataset.
  - Repository is connected to DAIR-V2X and OpenCOOD style cooperative perception tooling.
  - Prior local inspection recorded calibration folders such as lidar2cam and lidar2world in the expected branch.

### TUMTraf-V2X

- ID: tumtraf_v2x
- Venue/context: cooperative perception dataset
- Decision: defer_to_multimodal_branch
- Claim boundary: Multimodal dataset evidence only; not a monocular first-scene substitute.
- Preconditions: multimodal scope decision, license review, storage plan, GPU plan, access review
- Sources: https://tum-traffic-dataset.github.io/tumtraf-v2x/, https://arxiv.org/abs/2403.01316
- Verified observations:
  - Official page describes vehicle, infrastructure, and cooperative camera-LiDAR settings.
  - Official page reports BEV and 3D mAP benchmark rows for camera, LiDAR, and camera plus LiDAR configurations.
  - Official page lists CC BY-NC-SA 4.0 license.

### RESOLVE

- ID: resolve
- Venue/context: ECCV 2026
- Decision: watch_and_defer
- Claim boundary: Future benchmark evidence only until registration, storage, and benchmark setup are approved.
- Preconditions: registration approval, license review, storage plan, GPU plan, multimodal scope decision
- Sources: https://github.com/ASU-Suo-Lab/RESOLVE, https://arxiv.org/abs/2606.31895
- Verified observations:
  - Official repository describes a multi-resolution and multi-modal roadside cooperative perception dataset.
  - Repository says the dataset is available upon registration.
  - Repository data layout includes synchronized LiDAR and camera folders and benchmark-code release plans.

### AI City Challenge 2026

- ID: aicity_2026
- Venue/context: ECCV 2026 workshop
- Decision: watchlist_only
- Claim boundary: Trend evidence only unless a selected track provides calibration metadata or measured trajectories.
- Preconditions: specific track selection, dataset access review, calibration metadata audit, claim-evidence review
- Sources: https://www.aicitychallenge.org/
- Verified observations:
  - Official page states the 10th AI City Challenge is hosted at ECCV 2026.
  - Official page lists six tracks including multi-camera 3D perception, transportation safety understanding, anomalous events, generative traffic video forecasting, and cross-city object detection.
  - Official page lists July 2026 submission and workshop-paper deadlines.

### Camera and LiDAR BEV Fusion for Cooperative 3D Object Detection on TUMTraf V2X

- ID: drivex_tumtraf_bev_fusion_2026
- Venue/context: DriveX 2026 challenge report
- Decision: use_as_validation_warning
- Claim boundary: Method-comparison caution only; not a calibration baseline.
- Preconditions: split-overlap audit, train-test leakage audit, benchmark protocol review
- Sources: https://arxiv.org/abs/2606.12981
- Verified observations:
  - Paper describes camera and LiDAR BEV fusion for cooperative 3D object detection on TUMTraf V2X.
  - Paper reports that 44 of 50 public test frames were also present in released train or validation splits.
  - Paper quantifies how overlap can change reported mAP.

### CalibAnyView

- ID: calibanyview
- Venue/context: arXiv 2026
- Decision: track_not_first_wave
- Claim boundary: Conceptual direction only until code, data, or a scoped reimplementation exists.
- Preconditions: implementation source, multi-view or temporal data, reimplementation plan, comparison protocol
- Sources: https://arxiv.org/abs/2605.14615
- Verified observations:
  - Paper moves beyond single-view camera calibration in the wild.
  - Source supports future multi-view or temporal consistency direction.
  - No public project implementation is confirmed in this registry.

## Claim Policy

External source evidence and planning only; no local reproduction or empirical calibration is proven by this index.

Before method claims, require:
- approved scene intake bundle
- local command execution
- run manifest
- validated repo attempt note
- artifact-specific visual or numeric review
