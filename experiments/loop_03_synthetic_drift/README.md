# Loop 03: Synthetic Homography Drift

Purpose: stress-test the temporal stability metrics before real fixed-roadside footage is available.

## Why This Exists

Real footage is still required for any calibration claim. This loop is only a controlled sensitivity fixture. It answers a narrower but useful question:

```text
If the image-to-road homography changes by a small image-space perturbation, do our metrics expose the resulting world-coordinate drift?
```

This matters because small surveillance-camera movements can corrupt speed, braking, and reward features even when a single-frame reprojection test looks acceptable.

## Apply

Create a perturbed homography from an existing result:

```bash
python3 scripts/perturb_homography.py \
  --input outputs/homography/template_homography.json \
  --output outputs/homography/template_shift_5px.json \
  --label shift_5px_x \
  --image-translate 5 0 \
  --normalize
```

Score reference-versus-perturbed stability:

```bash
python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_5px.json \
  --output outputs/homography/template_synthetic_drift_stability.json
```

For full-image grid anchors:

```bash
python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_5px.json \
  --output outputs/homography/template_synthetic_drift_grid_stability.json \
  --image-width 800 \
  --image-height 600
```

## Verify

The loop passes only if:

- perturbed homography JSON files are written
- stability metrics report nonzero displacement for perturbed variants
- the reference-vs-reference score remains zero
- the analysis note clearly states that this is not real calibration evidence

## Interpretation

Use this loop to validate measurement machinery, choose warning thresholds, and explain why temporal stability must be evaluated separately from single-frame reprojection error.
