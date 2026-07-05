# Loop 1: Manual Homography Baseline

Goal: establish a concrete image-to-road-plane transform before evaluating deep calibration methods.

## Inputs

- One fixed roadside traffic video under `data/raw_videos/`.
- A validated scene card under `data/scenes/`.
- Extracted frames under `data/frames/<video_name>/`.
- A frame extraction `manifest.json` with provenance.
- A point-correspondence JSON file based on `data/annotations/homography_points.template.json`.

## Procedure

1. Register the scene:

```bash
python3 scripts/validate_scene_card.py \
  --card data/scenes/example.json \
  --require-storage \
  --strict
```

2. Extract frames:

```bash
python3 scripts/extract_frames.py \
  --video data/raw_videos/example.mp4 \
  --out-dir data/frames/example \
  --every-n-frames 60 \
  --max-frames 20
```

The extractor writes `manifest.csv` for quick review and `manifest.json` for provenance-aware research records. Use `--overwrite` only when intentionally replacing an earlier extraction in the same directory.

3. Choose one clear frame.

4. Fill a correspondence file:

```text
image_points: pixel points in the frame
world_points: road-plane points in meters or an arbitrary BEV coordinate system
```

5. Compute homography:

```bash
python3 scripts/validate_homography_points.py \
  --points data/annotations/example_points.json \
  --require-image
```

```bash
python3 scripts/compute_homography.py \
  --points data/annotations/example_points.json \
  --output outputs/homography/example_homography.json
```

5. If `input_image`, `warp_output`, and `warp_size` are present in the JSON, the script can also save a warped BEV image.

## Verification Criteria

- Homography matrix exists.
- Mean reprojection error is reported.
- Scene card passes `scripts/validate_scene_card.py --require-storage --strict`.
- Frame extraction `manifest.json` exists and includes provenance.
- Point annotation passes `scripts/validate_homography_points.py`.
- Projected road grid visually aligns with lane/crosswalk/road boundaries.
- If scale is metric, speed estimates from projected tracks are plausible.

## Failure Notes To Record

- Road is not planar.
- Chosen points are not on the same plane.
- Far-field points amplify error.
- Lens distortion makes straight road lines curve.
- Camera image is cropped/resized without consistent intrinsic scaling.
