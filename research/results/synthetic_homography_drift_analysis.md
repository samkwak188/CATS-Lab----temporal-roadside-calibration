# Synthetic Homography Drift Analysis

Date: 2026-07-04  
Loop: 1C  
Status: controlled sensitivity fixture, not real calibration evidence

## Purpose

This note records a controlled test of the temporal-stability machinery. It does not claim that a real roadside camera was calibrated. The goal is to verify that small homography perturbations produce measurable world-coordinate drift before applying the workflow to real fixed-camera footage.

## Inputs

Reference homography:

- `outputs/homography/template_homography.json`

Synthetic variants:

| Variant | Output | Perturbation |
|---|---|---|
| horizontal shift | `outputs/homography/template_shift_x_5px.json` | image translation of 5 px in x |
| vertical shift | `outputs/homography/template_shift_y_10px.json` | image translation of 10 px in y |
| slight rotation | `outputs/homography/template_rotate_0_5deg.json` | 0.5 degree clockwise image rotation around `(400, 300)` |

Stability outputs:

- `outputs/homography/template_synthetic_drift_stability.json`
- `outputs/homography/template_synthetic_drift_grid_stability.json`

## Source-Anchor Results

The source-anchor run used the 4 annotation points from `data/annotations/homography_points.template.json`.

| Result | Mean Drift | P95 Drift | Max Drift | Interpretation |
|---|---:|---:|---:|---|
| reference | 0.000000 | 0.000000 | 0.000000 | expected zero baseline |
| 5 px x-shift | 0.118056 | 0.125000 | 0.125000 | visible but small |
| 10 px y-shift | 1.022321 | 1.143507 | 1.145285 | crosses the 1.0 mean warning threshold |
| 0.5 deg rotation | 0.191829 | 0.298706 | 0.309038 | measurable rotation-induced drift |

## Grid-Anchor Results

The grid-anchor run used a 5 by 4 grid over an 800 by 600 image with the default 10 percent margin.

| Result | Mean Drift | P95 Drift | Max Drift | Interpretation |
|---|---:|---:|---:|---|
| reference | 0.000000 | 0.000000 | 0.000000 | expected zero baseline |
| 5 px x-shift | 0.112227 | 0.128205 | 0.128205 | consistent with source-anchor run |
| 10 px y-shift | 0.930719 | 1.207049 | 1.212880 | mean below threshold but high-end drift still visible |
| 0.5 deg rotation | 0.165745 | 0.332114 | 0.347991 | smaller mean but spatially uneven |

## Interpretation

The test confirms that `scripts/score_homography_stability.py` detects nonzero world-coordinate displacement from controlled image-space changes. It also shows why anchor choice matters: the same perturbation can cross a mean threshold on annotated source points while remaining below it on a broader grid, even though the p95 and max values still expose drift.

This supports the benchmark protocol decision to report mean, p95, and max displacement rather than relying on a single score.

## Limits

- The template homography is synthetic and not tied to an actual road image.
- The perturbations are image-space fixtures, not measured camera pose changes.
- Existing reprojection errors are copied from the base result because the perturbation tool modifies the homography result, not the original point correspondences.
- Real claims require actual fixed-camera video, measured or map-based coordinates, and visual inspection of BEV alignment.

## Next Action

Apply the same workflow to real fixed-roadside footage:

1. Extract frames from one fixed camera.
2. Annotate at least two time-separated frames.
3. Compute manual homographies.
4. Score stability on both annotation anchors and road-ROI grid anchors.
5. Compare against GeoCalib, AnyCalib, and a traffic vanishing-point method.
