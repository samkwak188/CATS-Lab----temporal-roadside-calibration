# Trajectory Feature Sensitivity Analysis

Date: 2026-07-05  
Loop: 1H  
Status: controlled synthetic downstream-feature fixture, not real traffic evidence

## Purpose

This note connects calibration quality to the downstream quantities that matter for movement, reward, and AV-like behavior analysis. A homography can look acceptable as a matrix while still changing projected vehicle positions, speeds, acceleration, time headway, or time-to-collision.

The test uses synthetic image tracks and synthetic homography perturbations. It verifies the analysis machinery only. It does not claim that a real roadside camera has been calibrated.

## Inputs

Track fixture:

- `data/annotations/vehicle_tracks.synthetic.example.json`

Homography variants:

| Variant | File | Meaning |
|---|---|---|
| reference | `outputs/homography/template_homography.json` | base template homography |
| x-shift | `outputs/homography/template_shift_x_5px.json` | 5 px image-space horizontal perturbation |
| y-shift | `outputs/homography/template_shift_y_10px.json` | 10 px image-space vertical perturbation |
| rotation | `outputs/homography/template_rotate_0_5deg.json` | 0.5 degree image-space rotation |

Output:

- `outputs/trajectory_sensitivity/template_synthetic_trajectory_sensitivity.json`

Command:

```bash
python3 scripts/analyze_trajectory_sensitivity.py \
  --tracks data/annotations/vehicle_tracks.synthetic.example.json \
  --homographies outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json \
  --output outputs/trajectory_sensitivity/template_synthetic_trajectory_sensitivity.json \
  --warn-position-rmse 0.05 \
  --warn-speed-delta 0.05
```

## Reference Feature Values

For the synthetic reference homography:

| Feature | Value |
|---|---:|
| follower mean speed | 2.701155 world-units/sec |
| leader mean speed | 2.655982 world-units/sec |
| follower mean absolute acceleration | 0.079933 world-units/sec2 |
| leader mean absolute acceleration | 0.074785 world-units/sec2 |
| pair mean THW | 2.336806 sec |
| pair minimum TTC | 120.982201 sec |
| pair mean TTC | 153.412729 sec |

These values are plausible only inside the synthetic coordinate system. They are not metric traffic measurements unless the homography world units are tied to measured distances.

## Sensitivity Results

| Homography | Position RMSE vs Reference | Max Position Error | Max Mean-Speed Delta | Interpretation |
|---|---:|---:|---:|---|
| reference | 0.000000 | 0.000000 | 0.000000 | expected zero baseline |
| 5 px x-shift | 0.120463 | 0.125945 | 0.000625 | position changes, speed nearly unchanged because motion is mostly longitudinal |
| 10 px y-shift | 1.060390 | 1.159031 | 0.031290 | materially larger position and speed-feature sensitivity |
| 0.5 deg rotation | 0.083082 | 0.121184 | 0.013845 | smaller than y-shift but still measurable |

Threshold warnings were produced for all three perturbations at `--warn-position-rmse 0.05`.

## Interpretation

The test supports the research thesis that calibration should be judged by downstream stability, not only by reprojection error or visual plausibility. The vertical image perturbation is especially important because perspective homographies can amplify small image-space changes into larger world-coordinate errors for road-plane analytics.

The x-shift result is also useful: it changed positions but barely changed mean speed for this synthetic motion pattern. That means the project should report multiple downstream features instead of assuming one metric captures all failures.

## Limits

- The tracks are synthetic and have no detector or tracker noise.
- The homographies are synthetic/template outputs.
- TTC values are very large because the synthetic vehicles have small relative closing speed.
- Real braking, reward, or AV-like claims require real tracks, metric scale, and scene validation.

## Next Real-Data Application

When real fixed-roadside footage is available:

1. Register the scene card in strict mode.
2. Extract frames with provenance.
3. Compute at least two homographies.
4. Run object detection/tracking or manually annotate short vehicle ground-contact tracks.
5. Run `scripts/analyze_trajectory_sensitivity.py` across manual homography, GeoCalib/AnyCalib-assisted geometry, and traffic VP baselines.
6. Report speed, acceleration, THW, TTC, and braking sensitivity before any reward or AV-like behavior interpretation.
