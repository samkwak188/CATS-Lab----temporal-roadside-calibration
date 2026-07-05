# Loop 2 Result: First Real-Scene Calibration Proof-Run

Date: 2026-07-05
Scene: `chiangmai_intersection`
Claim level reached: **Level 4 (temporal stability / drift detection)**, on real footage, with scale explicitly assumed.
Prior project ceiling: Level 1 (local smoke test on synthetic fixtures).

## Source and License

- Clip: "A intersection with traffic in Chiang Mai, Thailand" (Wikimedia Commons).
- Uploader/author: Amada44 (own work). License: **CC BY-SA 4.0** (attribution + share-alike).
- Source URL: https://commons.wikimedia.org/wiki/File:A_intersection_with_traffic_in_Chiang_Mai,_Thailand.ogv
- Local file: `data/raw_videos/chiangmai_intersection.ogv`, sha256 `1fea03b9...4d60d4`, 1920x1080, 29.97 fps, 14.48 s.

This is a public, license-clear clip used only to exercise the pipeline end-to-end on real pixels. It has no ground-truth calibration, distances, tracks, or AV labels.

## What Was Done (four pipeline arms)

### 1. Scene ingestion  -  Level 2 (achieved)
- Registered `data/scenes/chiangmai_intersection.json`; passes `validate_scene_card.py --require-storage --strict` (checksum verified against the stored file).
- Extracted 29 frames with `extract_frames.py` (every 15th frame, 0.5 s spacing); `manifest.json` carries per-frame hashes and provenance.

### 2. Single-frame geometry  -  Level 3 (achieved, scale assumed)
- Manually annotated 4 coplanar road points (frame_000002, t=1.0 s): near-left/near-right on the stop line, plus the crosswalk far corners. Treated as an **assumed 12.0 x 8.0 m ground rectangle** (`homography_points.chiangmai_intersection.json`).
- `compute_homography.py` -> `outputs/homography/chiangmai_intersection_homography.json`.
- **Independent geometric validation:** stop-line point D(470,952), *not used in the fit*, projects to world **(5.26, -0.04) m**  -  i.e. it lands within **4 cm** of the Y=0 stop line. The hand-picked homography is internally consistent.
- Visual review: `outputs/homography/chiangmai_intersection_overlay.png` (quad + 2 m world grid + check point on the frame).

### 3. Temporal stability / drift  -  Level 4 (achieved)
- ORB + RANSAC alignment between t=1.0 s and t=13.0 s over the static background: **1686 inliers**, median static-feature image displacement **~33 px** (p95 ~44 px). The nominally "fixed" camera **drifts measurably** over 12 s.
- Propagated the 4 corners to t=13.0 s automatically (not re-typed) and computed a second homography (`..._homography_t13.json`).
- `score_homography_stability.py` on quad-interior anchors: **median 1.23 m, mean 1.28 m, p95 1.96 m, max 2.14 m** world drift (`..._stability.json`). Tool warnings fire as intended.
- Note: anchors outside the annotated quad (far field / far right) diverge because the near-field homography is near-singular there  -  the calibration is only valid inside the annotated quad.

### 4. Downstream sensitivity  -  illustrative (below Level 6)
- Ran `analyze_trajectory_sensitivity.py` on a probe track placed **inside** the calibrated quad, through both real homographies (t=1 s reference vs t=13 s drifted).
- Result: the measured drift alone changes downstream estimates by **position RMSE 1.16 m, max 2.05 m, mean-speed delta 0.70 m/s (~2.5 km/h)**  -  a concrete demonstration that uncorrected camera drift corrupts speed/position.

## Honest Findings and Limits

1. **Real advance:** the project moved from synthetic-only (Level 1) to real scene ingestion + validated single-frame geometry + measured temporal drift (Levels 2-4).
2. **Camera drift is real and material:** ~33 px / 12 s -> ~1.2 m median ground error and ~0.7 m/s speed error if a single static calibration is reused. This directly supports the project's temporal-calibration hypothesis.
3. **Scale is assumed, not measured** (12x8 m rectangle from nominal geometry). Therefore **no metric-speed claim is made** (Level 6 forbidden without proven scale). All metric numbers are illustrative; the ~33 px image drift is the scale-independent, hard measurement.
4. **Coverage gap (real negative result):** the near-foreground calibration does **not** cover the mid-field lanes where traffic actually flows. A real tracked motorcyclist projected *past the homography horizon* (negative world Y). Real vehicle speeds require calibrating the receding road plane.

## Next Steps

- Calibrate the mid-field road plane (receding lane markings) so real vehicle tracks project sanely; then report real (still scale-assumed) speeds.
- Obtain at least one measured distance in-scene (or an approved ground-truth dataset such as BrnoCompSpeed) to convert Level 3-4 geometry into Level 6 metric analytics.
- Only after real metric tracks exist should any speed/behavior claim be made.

## Artifacts

- `data/scenes/chiangmai_intersection.json`
- `data/frames/chiangmai_intersection/manifest.json` (+ 29 frames)
- `data/annotations/homography_points.chiangmai_intersection*.json`, `stability_anchors.*.json`, `vehicle_tracks.chiangmai_intersection_probe.json`
- `outputs/homography/chiangmai_intersection_homography*.json`, `..._stability.json`, `..._overlay.png`
- `outputs/trajectory_sensitivity/chiangmai_intersection_sensitivity.json`
- `research/results/chiangmai_intersection_summary.md` / `.csv`
