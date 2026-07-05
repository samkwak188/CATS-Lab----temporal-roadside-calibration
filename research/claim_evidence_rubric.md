# Claim Evidence Rubric

Date: 2026-07-05  
Loop: 1I  
Purpose: Define what the project may claim at each evidence level, what proof is required, and what sources justify the gate.

## Why This Rubric Exists

The project goal is not simply to produce calibration-looking outputs. It is to support professional research claims about roadside camera calibration, traffic trajectories, reward-relevant features, and AV-like behavior.

This rubric prevents three common failures:

1. Treating an intrinsic-only method as complete traffic-camera calibration.
2. Treating a visually plausible homography as metric traffic evidence.
3. Treating behavior similarity as autonomous-vehicle identification.

## Source Principles

| Principle | Source | Rubric Consequence |
|---|---|---|
| Camera geometry separates intrinsics, extrinsics, distortion, projection, and pose. | https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html | Claims must name exactly which parameter or transform is estimated. |
| Roadside calibration can use line segments, semantic context, vehicle cues, optical flow, and vanishing point grouping. | https://www.mdpi.com/1424-8220/23/23/9527 | Scene-cue availability must be recorded before selecting a traffic-specific method. |
| Calibration errors include bias and uncertainty, not just mean error. | https://arxiv.org/abs/2107.13484 | Use perturbations, temporal drift, and uncertainty/sensitivity checks. |
| Fixed-camera homography to satellite/map coordinates can support speed, deceleration, braking severity, and safety analysis. | https://arxiv.org/abs/2601.17558 | Downstream claims require world-coordinate feature validation. |
| Road-geometry homography can be sensitive to far-field errors and planar-road violations. | https://arxiv.org/abs/2605.11900 | Score near/far anchors and downstream trajectory sensitivity. |
| Modern single-image calibration methods estimate useful but partial quantities such as intrinsics, gravity, dense rays, or FoV fields. | https://github.com/cvg/GeoCalib and https://github.com/javrtg/AnyCalib | Pair learned intrinsics/gravity with road-plane or traffic-specific evidence. |
| Traffic-specific VP methods use vehicle observations to recover road-scene geometry. | https://github.com/kocurvik/deep_vp and https://arxiv.org/abs/2103.11438 | deep_vp is a traffic-specific baseline, not a replacement for downstream validation. |
| Current traffic-video challenges emphasize Sim2Real, reasoning, safety, forecasting, and cross-city generalization. | https://www.aicitychallenge.org/ | Challenge trends can motivate evaluation, but are not calibration ground truth by default. |

## Claim Ladder

| Level | Claim Name | What May Be Claimed | Required Evidence | Forbidden Overclaim |
|---:|---|---|---|---|
| 0 | Source/readiness | A source, repo, or dataset was inspected. | URL, date checked, source type, source-specific observation, decision. | Do not claim reproduction or validation. |
| 1 | Local smoke test | Local code runs on templates or synthetic fixtures. | CLI help, regression check, compile check, output JSON, provenance. | Do not claim real calibration. |
| 2 | Scene ingestion | A real video or dataset clip is registered and reproducible. | strict scene card, checksum, storage path, license/privacy fields, frame `manifest.json`. | Do not claim geometry or analytics. |
| 3 | Single-frame geometry | One frame has a valid road-plane or pose estimate. | validated annotations, homography or pose JSON, reprojection metrics, visual BEV or overlay review. | Do not claim temporal stability or metric speed unless scale is proven. |
| 4 | Temporal stability | Geometry remains stable across frames/clips or detects drift. | 2+ comparable outputs, shared anchors, mean/p95/max drift, consecutive drift, scene-change notes. | Do not claim downstream feature stability. |
| 5 | Learned baseline comparison | A repo or method was fairly compared with local controls. | same frames, repo commit, exact command, output schema, runtime, method assumptions, comparison metric, completed comparison-readiness report. | Do not rank methods with different inputs or unverified outputs. |
| 6 | Metric traffic analytics | Speed, acceleration, braking, lane, TTC, or THW features are credible. | metric scale source, tracks, frame rate, sensitivity JSON, drift metrics, validation against ground truth or measured distances. | Do not claim physically meaningful speed from arbitrary units. |
| 7 | Research contribution | The project improves or clarifies state of practice. | controlled comparison against manual homography, GeoCalib/AnyCalib, traffic VP/map branch, and ground-truth-like dataset or measured lab evidence. | Do not claim novelty from infrastructure alone. |
| 8 | AV-like behavior inference | Behavior resembles an AV policy or target style. | calibrated trajectories, labels or controlled simulation, feature stability, classification protocol, bias/confound analysis. | Do not claim autonomous-vehicle identity without labels/fleet metadata. |

## Artifact-To-Claim Mapping

| Artifact | Supports Claim Level | Does Not Prove |
|---|---:|---|
| `research/evidence_ledger.md` | 0 | local execution |
| `research/run_manifests/*.json` | 1+ | correctness of method assumptions |
| `data/scenes/<scene>.json` | 2 | calibration quality |
| `data/frames/<scene>/manifest.json` | 2 | geometry |
| `outputs/homography/<scene>.json` | 3 | temporal stability, metric speed, learned superiority |
| visual-review note | 3+ companion evidence | geometry correctness by itself |
| `outputs/homography/<scene>_stability.json` | 4 | downstream feature stability |
| `research/results/calibration_output_summary.md` | 4-5 | claim readiness by itself |
| `outputs/trajectory_sensitivity/<scene>_sensitivity.json` | 6 | real-world truth unless tracks and scale are validated |
| external repo attempt note and packet | 5 entry evidence | fair comparison unless same frame set, local controls, visual review, and comparison-readiness report are present |
| `research/results/<scene>_comparison_readiness_<YYYYMMDD>.json` | 5 | metric traffic analytics, method superiority, or research contribution |
| `research/results/paper_evaluation_matrix_<YYYYMMDD>.json` | reporting control across Levels 0-8 | empirical evidence by itself |
| multimodal dataset result | 6-7 | monocular-only deployability |

## Evidence Upgrade Rules

| Current State | Upgrade Requires |
|---|---|
| Synthetic template outputs | real strict-registered scene and real extracted frames |
| One homography | second time-separated homography or candidate method output |
| Anchor drift metrics | trajectory feature sensitivity on the same scene |
| Intrinsic/gravity estimate | road-plane, VP, map, or pose connection |
| Completed external repo attempt | comparison-readiness report with local controls, same-frame check, visual review, stability, and downstream sensitivity |
| Qualitative BEV visualization | measured distances, map alignment, or benchmark ground truth |
| Synthetic downstream sensitivity | real tracks, metric scale, and detector/tracker error notes |
| AV-like hypothesis | labels, controlled simulation, or carefully stated proxy task |

## Method-Specific Claim Boundaries

| Method / Branch | Safe Claim | Unsafe Claim Without More Evidence |
|---|---|---|
| Manual homography | Road-plane projection from selected correspondences. | Complete camera calibration or automatic robustness. |
| GeoCalib | Intrinsics and gravity/horizon cues from an image or shared frame batch. | Metric road-plane transform or speed estimation. |
| AnyCalib | Intrinsics and distortion model comparison. | Extrinsic pose, gravity, or traffic analytics. |
| Perspective Fields / SOFI / CTRL-C | Horizon, up-vector, line, or VP-style diagnostic evidence. | Full road-plane calibration. |
| deep_vp | Vehicle-based vanishing point and traffic-scene calibration evidence. | Downstream speed/braking validity without tracks and scale. |
| TrafficLab-3D / satellite branch | CCTV-to-map projection workflow and downstream analytics when map evidence exists. | General automatic calibration for all roadside videos. |
| BrnoCompSpeed | Speed-estimation benchmark context. | Modern generalization unless reproduced under current environment. |
| RCooper / TUMTraf / RESOLVE | Multimodal roadside validation and 3D perception context. | Monocular-only calibration success. |
| MamV2XCalib / UniCalib | Sensor-assisted targetless calibration relevance. | Applicability to video-only lab data. |

## Risk Register

| Risk | Why It Matters | Detection Gate | Mitigation |
|---|---|---|---|
| No real footage | Prevents empirical calibration claims. | empty scene inventory | request lab footage or approved public sample |
| Unknown license/privacy | Prevents professional sharing. | strict scene card | record license and allowed outputs before analysis |
| No metric scale | Speed and distance are arbitrary. | scene card `known_distances`, map, speed ground truth | keep features in arbitrary units or acquire scale |
| Planar-road violation | Homography can distort vehicles and far field. | near/far anchor drift and BEV inspection | segment road plane or avoid unsupported regions |
| Lens distortion | Straight-line or homography assumptions can fail. | visual distortion, GeoCalib/AnyCalib output, residual pattern | undistort or use distortion-aware model |
| Cropped/resized video | Intrinsics and principal point may be inconsistent. | scene card resolution and preprocessing notes | record transforms and rescale intrinsics |
| PTZ/zoom/moved camera | Static calibration becomes invalid. | temporal drift metrics and scene card camera type | detect drift, split clips, recalibrate |
| Detector/tracker noise | Trajectory features may reflect perception errors. | track quality notes and sensitivity analysis | manual short-track check before automation |
| Benchmark leakage | Inflates claims. | dataset split audit | keep train/val/test provenance and cite split issues |
| AV-label absence | AV identity cannot be proven. | scene card `known_av_labels` | use AV-like behavior proxy only |

## Claim Review Checklist

Before a result is used in a report, answer:

1. What exact claim level is being asserted?
2. Which artifact proves that level?
3. Which artifact hash or manifest records the command?
4. Which assumptions are still unverified?
5. What would falsify the claim?
6. Which source supports the evaluation design?
7. What wording must be avoided?
8. Does the paper evaluation matrix allow this wording at the current claim level?

## Current Project Status Under This Rubric

| Area | Current Level | Reason |
|---|---:|---|
| Source research | 0 | primary repos, papers, and challenge pages have been inspected and documented |
| Local code scaffold | 1 | regression, compile, provenance, and synthetic outputs exist |
| Data ingestion | 1 | strict validator exists, but no real scene is registered |
| Single-frame real geometry | not achieved | no real frame and real annotations |
| Temporal real stability | not achieved | no real time-separated homographies |
| Learned baseline comparison | not achieved | no local frame set and no repo execution |
| Metric traffic analytics | not achieved | no metric scale or real tracks |
| AV-like behavior inference | not achieved | no labels, simulation, or real world-coordinate tracks |
