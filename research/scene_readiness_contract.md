# Scene Readiness Contract

Date: 2026-07-05  
Purpose: Define the intake gate for the first real or approved public fixed-roadside scene.

## Why This Exists

The project has validators for scene cards, frame manifests, homography points, trajectory tracks, and repo attempts. A first empirical scene still needs one consolidated report that answers:

```text
What can we defensibly claim right now, and what is missing for the next claim level?
```

`scripts/build_scene_readiness_report.py` is that intake report.

## Required First Command

After a scene card and frame manifest exist, build a readiness report:

```bash
python3 scripts/build_scene_readiness_report.py \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-json research/results/<scene>_readiness_report.json \
  --output-md research/results/<scene>_readiness_report.md
```

If homography annotations or downstream files already exist, include them:

```bash
python3 scripts/build_scene_readiness_report.py \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --homography-points data/annotations/<scene>.json \
  --homography-results outputs/homography/<scene>_reference.json \
  --stability-result outputs/homography/<scene>_stability.json \
  --tracks data/annotations/<scene>_tracks.json \
  --trajectory-sensitivity outputs/trajectory_sensitivity/<scene>_sensitivity.json \
  --output-json research/results/<scene>_readiness_report.json \
  --output-md research/results/<scene>_readiness_report.md
```

## Report Lanes

| Lane | What It Checks | Claim Impact |
|---|---|---|
| scene registration | strict scene card, source path, checksum, license/privacy fields | required for Level 2 |
| frame ingestion | frame manifest, frame paths, frame hashes, saved count | required for Level 2 |
| homography annotation | 4+ non-collinear point pairs and existing input image | readiness only, not Level 3 by itself |
| single-frame geometry | homography result JSON with provenance | required for Level 3 |
| temporal stability | stability result JSON with provenance | required for Level 4 |
| track annotation | image-space tracks with increasing timestamps | readiness for downstream analysis |
| trajectory sensitivity | sensitivity result JSON with provenance | supports downstream analysis but metric claims still need scale |
| external baseline planning | whether GeoCalib, AnyCalib, and deep_vp run plans can be generated | pre-execution readiness only |

## Claim-Ceiling Rule

The readiness report is conservative:

- scene card plus frame manifest can support at most Level 2
- annotations alone do not support geometry claims
- homography output is required for Level 3
- stability output is required for Level 4
- trajectory sensitivity without metric scale does not support Level 6 metric analytics
- external run plans and dry-run outputs do not support reproduction claims

## Required Handoff

For mentor-facing review of the first scene, provide:

- scene card
- frame manifest JSON
- readiness report JSON
- readiness report Markdown
- homography annotations, if available
- visual-review note after geometry or overlay artifacts exist
- run manifest that hashes the report and its inputs
- handoff packet JSON and Markdown after review artifacts are available

This report should be regenerated after every major scene artifact is added.
