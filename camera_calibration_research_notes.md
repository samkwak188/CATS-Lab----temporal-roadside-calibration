# Camera Calibration Research Notes

Date: 2026-05-29

## Mentor Context

The lab direction is camera calibration from roadside surveillance video streams. The motivating issue is that traffic cameras are usually fixed, but in practice they can drift, vibrate, or be perturbed by wind, weather, maintenance, or mounting changes. If downstream systems want accurate vehicle speed, trajectories, lane positions, and motion patterns from video alone, they need reliable camera geometry.

The research idea is to explore whether an end-to-end deep learning approach can take a sequence of video frames and estimate camera parameter matrices, including intrinsic and extrinsic parameters.

## Long-Term Research Goal

Bofeng described the broader goal as something like: detect car movements, connect those movements to a reward signal, and identify or infer the autonomous vehicle in the scene. The exact wording needs to be clarified later, but this means the camera calibration work is probably not the final product by itself. Calibration is likely an enabling layer for a larger traffic understanding or decision-analysis system.

Working interpretation:

- First, recover reliable camera geometry from roadside video.
- Then, use that geometry to estimate vehicle positions, speeds, trajectories, and interactions in real-world coordinates.
- Then, model vehicle movement patterns and possibly infer behavior, intent, or reward-like objectives.
- Finally, use those signals to identify which vehicle is autonomous, or to evaluate autonomous vehicle behavior among human-driven traffic.

This should shape the calibration work: the best calibration method may be the one that improves downstream movement/trajectory/reward inference, not only the one with the lowest standalone reprojection error.

## Core Camera Model

The usual projective camera model is:

```text
P = K [R | t]
```

Where:

- `P` is the full camera projection matrix.
- `K` is the intrinsic matrix.
- `R` and `t` are the extrinsic rotation and translation.
- Intrinsics include focal length, principal point, pixel scaling/skew, and sometimes distortion parameters.
- Extrinsics describe camera pose relative to some world coordinate system.

For roadside traffic video, the world frame is not automatic. It usually has to be defined by road plane geometry, lane markings, known object sizes, vehicle trajectories, a map/satellite image, LiDAR, or some other external cue.

## Key Research Reality

Full intrinsic plus extrinsic calibration from arbitrary monocular video alone is underconstrained unless the method assumes extra structure. Common assumptions include:

- Road is approximately planar.
- Vehicles move along dominant directions.
- Lane markings or road edges define vanishing points.
- The scene follows a Manhattan-world structure.
- Vehicle sizes or lane widths are known.
- Camera principal point is near the image center.
- Intrinsics remain constant across frames.
- Motion over time can be aggregated to reduce noise.

This is why the project is interesting: the learning system needs to infer geometry from weak cues, but the geometry still matters.

## Fundamentals To Learn First

- Pinhole camera model.
- Homogeneous coordinates.
- Intrinsic matrix `K`.
- Extrinsics `R` and `t`.
- Lens distortion models.
- Projective geometry.
- Homography between image plane and road plane.
- Vanishing points and horizon line.
- Reprojection error.
- OpenCV calibration APIs: `calibrateCamera`, `findHomography`, `solvePnP`, and `undistort`.

## First Practical Baselines

Start with a small reproducible baseline stack:

1. OpenCV checkerboard calibration.
   - Goal: understand what good calibration output looks like.
   - Output: `K`, distortion coefficients, reprojection error.

2. Road-plane homography.
   - Goal: map image coordinates to a bird's-eye road plane.
   - Output: image-to-ground transform for approximate speed/trajectory estimation.

3. Vanishing-point traffic calibration.
   - Goal: understand how vehicle direction and road geometry reveal camera pose.
   - Output: horizon line, vanishing points, focal length estimate, road orientation.

4. Deep learning single-image calibration.
   - Goal: test whether networks can predict useful intrinsics/extrinsics from appearance.
   - Output: focal length, FoV, pitch/roll, horizon, gravity direction, or distortion.

## Original Starting Repositories

| Project | Link | What It Estimates | Why It Matters | Caveat |
|---|---|---|---|---|
| DeepCalib | https://github.com/alexvbogdan/DeepCalib | Focal length and distortion from images/video frames | Good historical baseline for intrinsic calibration | Old stack: Python 2.7, Keras 2.1, TensorFlow 1.4, OpenCV 3.2.1 |
| deep_vp | https://github.com/kocurvik/deep_vp | Vehicle vanishing points and traffic camera calibration | Very relevant to roadside traffic scenes | More specific dataset assumptions; likely easier after understanding vanishing points |
| CTRL-C | https://github.com/jwlee-vcl/CTRL-C | Vanishing points, FoV, horizon line from image + line segments | Transformer-based calibration reference | Single-image, not roadside-video-specific |
| BrnoCompSpeed | https://github.com/JakubSochor/BrnoCompSpeed | Dataset/evaluation for traffic speed and calibration | Useful benchmark context | Large and older; data access may require contacting authors |

## More Recent Projects And Papers To Inspect

### Roadside / Traffic-Focused

| Project or Paper | Year | Link | Runnable? | Notes |
|---|---:|---|---|---|
| Automatic Roadside Camera Calibration with Transformers / TLCalib | 2023 | https://www.mdpi.com/1424-8220/23/23/9527/html | Paper found; no obvious official repo found | Very close to the lab topic. Uses Transformer-based vanishing point detection with vehicle and scene line features. |
| Toward Planet-Wide Traffic Camera Calibration | 2024 | https://openaccess.thecvf.com/content/WACV2024/html/Vuong_Toward_Planet-Wide_Traffic_Camera_Calibration_WACV_2024_paper.html | Paper/project direction; code availability should be checked again | Calibrates in-the-wild traffic cameras using street-level imagery and 3D reconstruction. Strong conceptual reference for real-world traffic cameras. |
| TrafficLab-3D | 2026 | https://github.com/duy-phamduc68/TrafficLab-3D | Yes | Applied CCTV traffic-analysis tool using MP4 CCTV footage plus Google Maps location. Calibration is staged/manual-ish, but the workflow is useful for learning how calibration supports speed, 3D boxes, and digital twins. |
| deep_vp | 2021 | https://github.com/kocurvik/deep_vp | Yes | Not very recent, but still one of the most directly relevant open traffic-camera calibration repos. |

### Recent Single-Image / Monocular Learning-Based Calibration

| Project or Paper | Year | Link | Runnable? | Notes |
|---|---:|---|---|---|
| GeoCalib | 2024 | https://github.com/cvg/GeoCalib | Yes | ECCV 2024. Estimates camera intrinsics and gravity direction from a single image. Supports multiple camera models and has inference/demo code. Good first modern repo to run. |
| MSCC | 2024 | https://openaccess.thecvf.com/content/WACV2024/html/Song_MSCC_Multi-Scale_Transformers_for_Camera_Calibration_WACV_2024_paper.html | Paper found; no obvious official repo found | WACV 2024. Multi-scale transformers for camera calibration from single images. Useful architecture reference. |
| SOFI | 2024 | https://github.com/SebastianJanampa/SOFI | Yes | BMVC 2024. Improves line-query transformer calibration, especially using multi-scale deformable attention. Estimates parameters like zenith vanishing point and horizon line. |
| Manhattan Deep Calib | 2024 | https://github.com/panasonic-ai/manhattan-deep-calib | Project page, not full code | CVPR 2024. Heatmap regression for fisheye calibration under Manhattan-world assumptions. Relevant if traffic cameras are wide-angle/fisheye. |
| DiffCalib | 2025 | https://github.com/zjutcvg/DiffCalib | Yes | AAAI 2025 oral. Reformulates monocular intrinsic calibration as diffusion-based dense incident map generation, with depth estimation. |
| DM-Calib | 2025 | https://github.com/JunyuanDeng/DM-Calib | Yes | ICCV 2025. Diffusion-based pinhole intrinsic calibration from a single RGB image. Interesting if you want modern diffusion-model approaches. |
| AnyCalib | 2025 | https://github.com/javrtg/AnyCalib | Yes | ICCV 2025. Model-agnostic single-view intrinsic calibration. Predicts rays/FoV fields and fits multiple camera models. Strong modern candidate after GeoCalib. |

### Sensor-Assisted / LiDAR-Camera Calibration

These are adjacent to the lab topic. They estimate camera-LiDAR extrinsics, not monocular camera-only calibration, but they are useful if the lab has infrastructure LiDAR or V2X sensors.

| Project or Paper | Year | Link | Runnable? | Notes |
|---|---:|---|---|---|
| RLCFormer | 2024 | https://www.sciencedirect.com/science/article/pii/S2405844024145379 | Paper found; no obvious official repo found | Roadside LiDAR-camera calibration with transformer. Important because it is specifically roadside. |
| MDPCalib | 2024 | https://github.com/robot-learning-freiburg/MDPCalib | Yes | RAL 2024. Target-less camera-LiDAR calibration using motion and deep point correspondences. Strong engineering reference, but ROS/KITTI setup is heavier. |
| UniCalib | 2026 | https://github.com/han-15/UniCalib | Yes | WACV 2026. Targetless LiDAR-camera calibration via probabilistic flow on unified depth representations. Recent and runnable, but sensor-assisted rather than video-only. |

### Survey / Index

| Resource | Link | Why It Helps |
|---|---|---|
| Awesome Deep Camera Calibration | https://github.com/KangLiao929/Awesome-Deep-Camera-Calibration | Maintained list tied to a survey. Useful for finding methods, datasets, and benchmark trends. |

## Suggested First Two-Week Plan

### Week 1: Geometry And Baselines

- Read/watch basics on pinhole model, homography, vanishing points, and reprojection error.
- Run a small OpenCV checkerboard calibration.
- Run a homography example on one traffic frame with manually selected road-plane points.
- Write down what information each method needs and what parameters it returns.

### Week 2: Reproduce Modern Methods

- Try GeoCalib on still frames from traffic videos.
- Try AnyCalib if GeoCalib setup works smoothly.
- Try deep_vp or CTRL-C after understanding vanishing points and line segments.
- Save outputs in a simple comparison table:

| Method | Input | Output | Needs manual labels? | Traffic-specific? | Easy to run? | Notes |
|---|---|---|---|---|---|---|
| OpenCV checkerboard | calibration images | `K`, distortion | yes | no | high | baseline only |
| Homography | 4+ road-plane point pairs | image-to-road mapping | yes | yes | high | useful for speed/BEV |
| DeepCalib | image/video frames | focal length, distortion | no | no | low | old dependencies |
| GeoCalib | single frame | intrinsics, gravity | no | no | likely high | modern first target |
| AnyCalib | single frame | intrinsics/rays/FoV field | no | no | likely medium | modern and flexible |
| deep_vp | traffic video/images | vanishing points/calibration | no/depends | yes | medium | traffic-specific |
| CTRL-C/SOFI | image + lines | VP/FoV/horizon | no | no | medium | transformer architecture reference |

## Questions To Ask Mentor Later

- Do we have access to actual lab roadside camera videos?
- Do we have ground-truth calibration for any cameras?
- Are the cameras monocular only, or do we also have LiDAR/radar/map data?
- Are we interested in intrinsic drift, extrinsic perturbation, or both?
- Should the first target be single-frame calibration or temporal calibration from frame sequences?
- What downstream metric matters most: speed error, trajectory error, BEV alignment, or reprojection error?

## My Recommended Starting Order

1. Learn the geometry.
2. Run OpenCV checkerboard and homography examples.
3. Run GeoCalib on traffic frames.
4. Run AnyCalib on the same frames.
5. Run deep_vp or CTRL-C/SOFI for vanishing-point-style calibration.
6. Compare outputs qualitatively by drawing horizon lines, vanishing points, virtual grids, and BEV projections.
7. Only then consider training or fine-tuning a model.

## Possible Research Direction After Reproduction

Once baseline methods run, a natural research question is:

Can a sequence model improve calibration stability for fixed roadside cameras by aggregating weak geometry cues over time?

Possible formulation:

- Input: short frame sequence from a fixed traffic camera.
- Intermediate cues: vehicle detections, optical flow, trajectories, line segments, horizon/VP estimates.
- Output: stable intrinsics and extrinsics, or changes in extrinsics relative to a reference calibration.
- Losses: reprojection consistency, trajectory straightness on road plane, vanishing point consistency, temporal smoothness, speed plausibility if ground truth exists.

This connects directly to the mentor's idea while keeping the first steps grounded in existing projects.
