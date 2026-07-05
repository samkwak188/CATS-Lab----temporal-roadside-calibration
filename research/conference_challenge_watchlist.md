# Conference, Workshop, and Challenge Watchlist

Date: 2026-07-05  
Purpose: Track where current work in camera calibration, roadside perception, and traffic video analytics appears.

## Core Computer Vision Venues

| Venue | Why It Matters | Sources Already Identified |
|---|---|---|
| CVPR | Major venue for camera calibration, datasets, 3D perception, traffic datasets | Manhattan Deep Calib, Perspective Fields, RCooper |
| ICCV | Major venue for camera calibration and autonomous driving perception | AnyCalib, DM-Calib |
| ECCV | Major venue for calibration, geometry, and perception | GeoCalib, RESOLVE |
| WACV | Applied vision venue with traffic-camera calibration work | Toward Planet-Wide Traffic Camera Calibration, MSCC |
| BMVC | Vision venue with calibration transformer work | SOFI |

## Transportation / ITS Venues

| Venue | Why It Matters | Research Use |
|---|---|---|
| IEEE ITSC | Traffic surveillance, speed estimation, automated driving datasets | Look for calibration and traffic speed papers |
| IEEE IV | Intelligent vehicles, infrastructure perception, V2X | Look for roadside/V2X calibration and tracking |
| IROS / ICRA | Robotics calibration and perception | Useful for camera-LiDAR and self-calibration methods |

## Challenge / Summit-Style Sources

| Source | Why It Matters | Current Action |
|---|---|---|
| AI City Challenge: https://www.aicitychallenge.org/ | Current real-world transportation video challenge tasks | Track annual tasks and datasets |
| DriveX / TUMTraf V2X challenge reports | Shows current cooperative 3D detection practice and pitfalls | Use as validation caution |
| Waymo Open Dataset challenges | Motion forecasting and sim-agent metrics | Use for downstream behavior metrics |
| Argoverse challenges | Motion forecasting and map-based trajectory modeling | Use after camera-to-world tracks exist |

## 2026 AI City Update

Verified on 2026-07-05: the 2026 AI City Challenge is hosted with ECCV 2026 and lists six tracks:

| Track | Topic | Calibration Relevance |
|---|---|---|
| 1 | Multi-camera 3D perception, Sim2Real | Useful trend for multi-camera 3D tracking, not a roadside calibration benchmark by itself |
| 2 | Transportation safety understanding and captioning, Sim2Real | Useful for downstream safety language/reasoning goals |
| 3 | Anomalous events in transportation | Useful for CCTV reasoning and event detection, not geometry ground truth |
| 4 | Text-based person re-identification, Sim2Real | Low relevance to vehicle calibration |
| 5 | Generative traffic video forecasting | Useful for future traffic prediction context |
| 6 | Cross-city object detection | Useful for geographic generalization and privacy-preserved traffic imagery |

Current important dates from the official page: submissions due July 10, 2026; workshop papers due July 24, 2026; presentations and awards at ECCV 2026 on September 8, 2026.

Research implication: use AI City as a trend and dataset source, not as calibration ground truth unless a specific track releases calibration metadata or measured trajectories.

Loop 1P implication: AI City 2026 remains a watchlist/source-discovery item. It should not displace RoundaboutHD as the first public fallback because the current challenge page does not by itself establish calibration metadata, metric scale, or speed ground truth for a selected fixed-roadside scene.

## Loop 1V Source-Index Update

`research/results/external_source_index_20260705.md` now records AI City Challenge 2026 as `watchlist_only`. It also records the DriveX/TUMTraf BEV-fusion report as `use_as_validation_warning` because that report documents train/validation/test overlap risk in a challenge setting.

Research implication: challenge results should be audited for split overlap and calibration metadata before they are used as evidence. Challenge pages can guide trends and dataset discovery, but they do not replace scene-level intake, calibration artifacts, or local reproduction.

## Watchlist Queries

Run these searches periodically:

```text
roadside camera calibration WACV CVPR ICCV ECCV
traffic camera calibration vanishing point transformer
infrastructure camera calibration V2X LiDAR roadside
camera calibration from video sequence temporal drift
traffic video speed estimation calibration benchmark
autonomous vehicle detection from behavior trajectory
inverse reinforcement learning traffic trajectories
```

## Review Cadence

- Weekly during active literature review.
- Before mentor meetings.
- Before choosing a new baseline to implement.
- Before writing any formal proposal or paper summary.
