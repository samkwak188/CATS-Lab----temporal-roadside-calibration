# Loop 04: Downstream Trajectory Feature Sensitivity

Purpose: measure how calibration choices affect projected vehicle tracks, speed, acceleration, THW, and TTC.

## Inputs

For a real scene, prepare:

```text
data/scenes/<scene>.json
data/frames/<scene>/manifest.json
data/annotations/<scene>_tracks.json
outputs/homography/<scene>_reference.json
outputs/homography/<scene>_candidate.json
```

For the current synthetic fixture, use:

```text
data/annotations/vehicle_tracks.synthetic.example.json
outputs/homography/template_homography.json
outputs/homography/template_shift_x_5px.json
outputs/homography/template_shift_y_10px.json
outputs/homography/template_rotate_0_5deg.json
```

## Apply

```bash
python3 scripts/analyze_trajectory_sensitivity.py \
  --tracks data/annotations/vehicle_tracks.synthetic.example.json \
  --homographies outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json \
  --output outputs/trajectory_sensitivity/template_synthetic_trajectory_sensitivity.json \
  --warn-position-rmse 0.05 \
  --warn-speed-delta 0.05
```

## Verify

The loop is not complete until these exist:

- trajectory sensitivity JSON with provenance
- projected world-track samples
- speed and acceleration summaries for every track
- THW/TTC summaries for configured follower/leader pairs
- sensitivity deltas versus the reference homography
- written interpretation under `research/results/`

## Interpretation

This loop is a downstream utility check. It does not prove real calibration unless the scene card, frame manifest, homographies, tracks, and metric scale are real and validated.

Use it before reward or AV-like behavior analysis. A behavior feature is only credible when it remains stable under plausible calibration uncertainty or when the uncertainty is explicitly reported.

