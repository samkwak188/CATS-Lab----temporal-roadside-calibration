# Annotated Bibliography: Roadside Camera Calibration, Trajectory Analysis, and AV-Like Behavior

Date: 2026-07-04  
Purpose: Provide a professional reading layer over the evidence ledger. This file explains why each source matters and how it should affect experiments.

## Reading Priority

| Priority | Read / Inspect | Reason |
|---:|---|---|
| 1 | OpenCV calib3d + homography docs | Baseline implementation must be correct before deep methods |
| 2 | GeoCalib and AnyCalib repos/papers | Best immediate modern single-image baselines |
| 3 | deep_vp and TLCalib | Most traffic-specific calibration direction |
| 4 | TrafficLab-3D and Planet-Wide Traffic Camera Calibration | Practical workflows for CCTV-to-map and scalable traffic camera calibration |
| 5 | TUMTraf-V2X, RCooper, RESOLVE | Ground-truth-like multimodal sources for later validation |
| 6 | IRL / AV behavior papers | Downstream research once calibrated tracks are stable |

## Structured Source Index

Loop 1V adds the structured source registry and generated index:

- `data/external_sources/calibration_source_registry.json`
- `research/results/external_source_index_20260705.md`

The generated index is now the authoritative local decision layer for external sources. It records 12 primary-source-backed entries, including GeoCalib, AnyCalib, deep_vp, TrafficLab-3D, RoundaboutHD, SOFI, RCooper, TUMTraf-V2X, RESOLVE, AI City Challenge 2026, the DriveX/TUMTraf BEV-fusion validation warning paper, and CalibAnyView.

Current first-wave source decision:

1. GeoCalib after approved real frames.
2. AnyCalib on the same frames after GeoCalib.
3. deep_vp preview after intrinsic baselines.

The source index is Level 0 source/readiness evidence. It does not prove local reproduction.

## Core Geometry and Baselines

### OpenCV Camera Calibration and 3D Reconstruction

Source: https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html  
Type: official documentation

OpenCV's calib3d documentation defines the projective model used throughout this research: intrinsic matrix, extrinsic transformation, homogeneous coordinates, distortion, and pose recovery. It is the implementation reference for the local homography and future `solvePnP` baselines.

Research implication: every learned method should be compared against simple OpenCV baselines where the required correspondences exist. If the learned method does not improve downstream BEV alignment, speed, or trajectory quality, it is not yet useful.

### OpenCV Homography and Camera Calibration Tutorials

Sources:

- https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html
- https://docs.opencv.org/4.x/d1/de0/tutorial_py_feature_homography.html

These tutorials support two practical baselines: checkerboard calibration and planar homography. Checkerboard calibration teaches what valid `K`, distortion, and reprojection errors look like. Homography is the minimum viable path from traffic frames to bird's-eye-view coordinates.

Research implication: Loop 1 should use manual homography first. This gives a concrete road-plane transform before deep methods are introduced.

## Roadside / Traffic Calibration

### DeepCalib

Source: https://github.com/alexvbogdan/DeepCalib  
Type: GitHub repository

DeepCalib is a historical learning-based baseline for focal length and distortion from images/video frames. Its dependency stack is old, so the main value is conceptual and comparative rather than immediate reproduction.

Research implication: do not spend the first week fighting old dependencies. Use it as a historical baseline and citation, while prioritizing GeoCalib and AnyCalib.

### Traffic Camera Calibration via Vehicle Vanishing Point Detection / deep_vp

Sources:

- Repo: https://github.com/kocurvik/deep_vp
- Paper: https://arxiv.org/abs/2103.11438

This is one of the most directly relevant open traffic-camera calibration repos. It predicts vanishing point heatmaps associated with vehicles and uses multiple vehicle observations to estimate focal length and road-plane orientation.

Research implication: deep_vp is the first traffic-specific method to try after manual homography. Its assumptions are compatible with fixed roadside cameras where vehicles reveal dominant travel directions.

### Automatic Roadside Camera Calibration with Transformers / TLCalib

Source: https://www.mdpi.com/1424-8220/23/23/9527  
Type: Sensors 2023 paper

TLCalib is highly aligned with the mentor's topic. It combines scene line segments, vehicle optical-flow tracking, vehicle edge segments, and a transformer-based feature fusion module to cluster line segments into three vanishing point groups.

Research implication: even if no official repo is available, the method provides an architecture blueprint for a future sequence model: traffic-scene geometry plus vehicle cues, not image appearance alone.

### Toward Planet-Wide Traffic Camera Calibration

Source: https://openaccess.thecvf.com/content/WACV2024/html/Vuong_Toward_Planet-Wide_Traffic_Camera_Calibration_WACV_2024_paper.html  
Type: WACV 2024 paper

This work calibrates in-the-wild traffic cameras using street-level imagery and metric 3D reconstruction. It matters because it addresses large-scale traffic-camera deployment, not a carefully controlled lab setup.

Research implication: if the lab can access map/street-level imagery, calibration can be treated as a cross-view localization and reconstruction problem. This is likely stronger than video-only calibration for fixed public cameras.

### Automated Camera Calibration via Homography Estimation with GNNs

Source: https://arxiv.org/abs/2311.02598  
Type: arXiv 2023 paper

This work uses intersection topology and graph neural networks to estimate homography from synthetic BEV viewpoint graphs. It is not purely traffic-video-only, but it is relevant when a road layout or intersection map is available.

Research implication: this supports the map/topology branch of the project. If satellite or lane-map information exists, do not restrict the method to image-only cues.

### Homography Estimation in Complex Topological Scenes

Source: https://arxiv.org/abs/2308.01086  
Type: IEEE IV 2023 / arXiv paper

This paper explicitly motivates automated recalibration because surveillance cameras can be affected by environmental conditions and small camera movements. It uses a topological homography-estimation approach rather than relying on controlled calibration targets.

Research implication: this supports the temporal drift loop. The project should evaluate whether small image or pose changes cause enough world-coordinate drift to corrupt traffic analytics.

### TrafficLab-3D

Source: https://github.com/duy-phamduc68/TrafficLab-3D  
Type: GitHub project and linked report/demo

TrafficLab-3D is an applied CCTV-to-map traffic analysis workflow. It includes staged calibration, object detection/tracking, satellite projection, speed/orientation, and digital-twin visualization.

Research implication: use it as a practical workflow reference. It is not the final automatic calibration answer, but it shows what downstream tools need from calibration.

### Mobile Traffic Camera Calibration from Road Geometry

Source: https://arxiv.org/abs/2605.11900  
Type: arXiv 2026 paper

Although UAV-based rather than fixed roadside-only, this paper is useful because it explicitly studies road-geometry homography, BEV tracks, speed, heading, and cuboids. It also emphasizes sensitivity to far-field homography errors and the planar-road assumption.

Research implication: include sensitivity analysis in the research. Far-field vehicles and non-planar roads can break speed and reward features even if the projection looks visually plausible.

### Measuring Braking Behavior Using Camera-to-Satellite Homography Rectification

Source: https://arxiv.org/abs/2601.17558  
Type: VEHITS 2026 / arXiv paper

This paper is important because it directly connects fixed traffic-camera rectification to downstream behavior measurements: speed, deceleration, braking severity, and spatial braking patterns. It uses camera-to-satellite homography rectification rather than treating calibration as an isolated geometry output.

Research implication: this is the clearest bridge from the calibration layer to Bofeng's reward/movement direction. After manual homography works, the next serious downstream feature should be braking/deceleration stability, because it is interpretable, measurable, and safety-relevant.

### MamV2XCalib

Sources:

- Paper: https://arxiv.org/abs/2507.23595
- Repo: https://github.com/zhuyaoye/MamV2XCalib

MamV2XCalib is relevant if the lab has infrastructure cameras and vehicle-side LiDAR. It targets infrastructure camera calibration using passing AV LiDAR and temporal modeling with a state-space model.

Research implication: if V2X data exists, the project should include a sensor-assisted calibration branch. This is not the same as video-only calibration, but it may be the most practical route for real roadside deployments.

### MDPCalib, RLCFormer, and UniCalib

Sources:

- MDPCalib: https://github.com/robot-learning-freiburg/MDPCalib
- RLCFormer: https://www.sciencedirect.com/science/article/pii/S2405844024145379
- UniCalib: https://github.com/han-15/UniCalib

These works are camera-LiDAR or cross-sensor calibration methods rather than monocular video-only calibration methods. They matter if the lab has infrastructure LiDAR, vehicle-side LiDAR, or V2X data. MDPCalib is mature but ROS/KITTI-oriented, RLCFormer is specifically roadside, and UniCalib is recent but requires depth preprocessing and CUDA components.

Research implication: keep these as a separate branch. They should not distract from the monocular baseline, but they provide a realistic deployment path if video-only calibration is too weak.

## Modern Deep Calibration

### GeoCalib

Sources:

- Repo: https://github.com/cvg/GeoCalib
- Paper: https://arxiv.org/abs/2409.06704

GeoCalib estimates intrinsics and gravity direction from a single image using learning plus geometric optimization. The repo provides inference, demo code, camera model options, and a multi-image/shared-intrinsics interface.

Research implication: this is the first modern baseline to run on traffic keyframes. It provides gravity/horizon cues that matter for road-plane reasoning, even though it is not traffic-specific.

### AnyCalib

Sources:

- Repo: https://github.com/javrtg/AnyCalib
- Paper: https://arxiv.org/abs/2503.12701

AnyCalib estimates intrinsics for multiple camera models by predicting dense rays/FoV fields and fitting the selected camera model. It supports pinhole, Brown-Conrady, Kannala-Brandt, UCM/EUCM, and related models.

Research implication: this is the best companion to GeoCalib for intrinsic and distortion robustness. It is especially relevant if traffic videos are cropped, stretched, or lens-distorted.

### Perspective Fields

Sources:

- Paper: https://arxiv.org/abs/2212.03239
- Repo: https://github.com/jinlinyi/PerspectiveFields

Perspective Fields predict local perspective properties using up-vectors and latitude. This is interpretable and useful for visual diagnostics.

Research implication: use it as a sanity baseline for horizon/up-vector structure if GeoCalib or SOFI setup becomes difficult.

### SOFI and MSCC

Sources:

- SOFI repo: https://github.com/SebastianJanampa/SOFI
- MSCC paper: https://openaccess.thecvf.com/content/WACV2024/html/Song_MSCC_Multi-Scale_Transformers_for_Camera_Calibration_WACV_2024_paper.html

SOFI improves transformer-based camera calibration with enhanced line queries and multi-scale deformable attention. MSCC is a related multi-scale transformer reference.

Research implication: these are important if the lab wants transformer architecture ideas for line-based calibration. They are less immediately practical than GeoCalib/AnyCalib because line/CUDA setup may be heavier.

### DiffCalib and DM-Calib

Sources:

- DiffCalib: https://github.com/zjutcvg/DiffCalib
- DM-Calib: https://github.com/JunyuanDeng/DM-Calib

These are modern diffusion-based intrinsic calibration methods. They are scientifically interesting but likely heavier to run.

Research implication: defer until the basic image/homography/GeoCalib/AnyCalib baselines are complete. Use one diffusion method as a comparator only if GPU time is available.

### CalibAnyView and Self-Supervised Video Calibration

Sources:

- CalibAnyView: https://arxiv.org/abs/2605.14615
- Self-Supervised Camera Self-Calibration from Video: https://arxiv.org/abs/2112.03325

These sources support the sequence-calibration direction. CalibAnyView explicitly uses multiple views and geometric consistency; the self-supervised video calibration paper estimates per-sequence camera parameters from raw video.

Research implication: they justify the future goal of temporal calibration, but they are not yet the first reproducible traffic-camera baseline.

### Inferring Bias and Uncertainty in Camera Calibration

Source: https://arxiv.org/abs/2107.13484

This paper frames calibration error in terms of bias and uncertainty and supports using simulations to reveal weaknesses that are not obvious from a single calibration output.

Research implication: synthetic perturbation tests should be treated as uncertainty/sensitivity checks, not as real-world proof. They are useful for choosing metrics and thresholds before running real data.

## Datasets, Workshops, and Challenge Sources

### BrnoCompSpeed

Source: https://github.com/JakubSochor/BrnoCompSpeed

BrnoCompSpeed remains central for traffic speed-estimation literature. It is older, but it provides a useful benchmark context for calibration-driven speed estimation.

Research implication: use it for speed-calibration references and possibly reproduction if data access is practical.

### TUMTraf-V2X, RCooper, and RESOLVE

Sources:

- TUMTraf-V2X: https://tum-traffic-dataset.github.io/tumtraf-v2x/
- RCooper: https://github.com/AIR-THU/DAIR-RCooper
- RESOLVE: https://github.com/ASU-Suo-Lab/RESOLVE

These are the most useful modern roadside multimodal datasets identified so far. They provide roadside camera/LiDAR data, 3D boxes, tracking, calibration files, or benchmark code.

Research implication: if the project needs ground-truth-like validation, these datasets are more valuable than unlabeled public traffic videos.

### AI City Challenge and DriveX/TUMTraf Challenge Reports

Sources:

- AI City Challenge: https://www.aicitychallenge.org/
- DriveX/TUMTraf report: https://arxiv.org/abs/2606.12981

AI City tracks current transportation-video challenge tasks. The 2026 challenge includes transportation safety understanding, anomalous transportation events, generative traffic video forecasting, and cross-city object detection. The DriveX/TUMTraf report is useful both as a BEV fusion example and as a warning that benchmark leakage or split overlap can invalidate claims.

Research implication: challenge sources are useful for staying current, but validation design must be audited carefully. AI City is a trend and dataset source, not calibration ground truth unless a specific track releases calibration metadata or measured trajectories.

## Reward and AV-Like Behavior

### Objective-Aware Traffic Simulation via IRL

Source: https://arxiv.org/abs/2105.09560

This paper frames traffic simulation as inverse reinforcement learning and learns reward/objective signals from real trajectories.

Research implication: supports Bofeng's "movement with reward" language. Use only after trajectories are calibrated and stable.

### DriveIRL and GAIL

Sources:

- DriveIRL: https://arxiv.org/abs/2206.03004
- GAIL: https://papers.nips.cc/paper/2016/hash/cc7e2b878868cbae992d1fb743995d8f-Abstract.html

DriveIRL uses maximum entropy IRL for autonomous driving trajectory scoring. GAIL is a general imitation learning framework.

Research implication: these are downstream behavior-modeling references. The project should first compute reliable speed, acceleration, lane, gap, TTC, THW, and yielding features.

### Detecting Autonomous Vehicles from Behavior Analysis

Source: https://arxiv.org/abs/2403.09571

This paper directly supports the AV-like behavior inference direction.

Research implication: do not claim true AV identification without labels. The responsible first target is AV-like behavior classification with careful confound analysis.
