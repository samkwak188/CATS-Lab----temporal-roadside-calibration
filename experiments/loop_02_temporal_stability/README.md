# Loop 02: Temporal Homography Stability

Purpose: measure whether camera calibration remains stable across frames, clips, or competing methods.

## Inputs

Prepare one fixed-camera traffic scene:

```text
data/raw_videos/<scene>.mp4
data/scenes/<scene>.json
data/frames/<scene>/
data/frames/<scene>/manifest.json
data/annotations/<scene>_<frame>.json
```

Each annotation file should contain:

- `input_image`
- `image_points`
- `world_points`
- optional `warp_output`
- optional `warp_size`

## Apply

Validate the scene card before interpreting calibration outputs:

```bash
python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene>.json \
  --require-storage \
  --strict
```

Validate each annotation:

```bash
python3 scripts/validate_homography_points.py \
  --points data/annotations/<scene>_<frame>.json \
  --require-image
```

Compute each homography:

```bash
python3 scripts/compute_homography.py \
  --points data/annotations/<scene>_<frame>.json \
  --output outputs/homography/<scene>_<frame>.json
```

Score stability across the results:

```bash
python3 scripts/score_homography_stability.py \
  --results outputs/homography/<scene>_frame_000.json outputs/homography/<scene>_frame_300.json \
  --output outputs/homography/<scene>_stability.json \
  --image-width 1920 \
  --image-height 1080
```

If a custom road ROI is better than a full-image grid, create an anchor JSON:

```json
{
  "anchors": [
    [700, 650],
    [950, 650],
    [700, 850],
    [950, 850]
  ]
}
```

Then run:

```bash
python3 scripts/score_homography_stability.py \
  --results outputs/homography/<scene>_frame_000.json outputs/homography/<scene>_frame_300.json \
  --anchors data/annotations/<scene>_anchors.json \
  --output outputs/homography/<scene>_stability.json
```

## Verify

The loop is not complete until these exist:

- validated point files
- strict-validated scene card
- frame extraction `manifest.json` with provenance and frame hashes
- at least two homography JSON results
- one stability JSON result
- visual BEV check when images are available
- a short analysis note under `research/results/`

## Interpretation

Use `mean_displacement_world_units` for overall stability, `p95_displacement_world_units` for near-worst-case behavior, and `max_displacement_world_units` to catch severe far-field or ROI-specific failures.

Good-looking reprojection error on manually selected points does not prove temporal stability. A homography can fit four points and still move distant anchors enough to corrupt speed, braking, or reward features.
