# Visual Review Contract

Date: 2026-07-05  
Purpose: Make calibration visual inspection auditable before mentor-facing or paper-facing claims.

## Why This Exists

Numerical metrics can hide obvious calibration failures:

- near-field points align while far-field road geometry is warped
- BEV looks plausible but lane/curb geometry bends incorrectly
- horizon or gravity outputs disagree with the visible scene
- lens distortion, cropping, resizing, occlusion, or weather explains residual error
- projected vehicle contact points are not on the road plane

For that reason, every real-scene geometry claim should have a visual-review note.

## Required Command

Validate a visual-review note before using it as evidence:

```bash
python3 scripts/validate_visual_review_note.py \
  --note research/results/<scene>_visual_review_<YYYYMMDD>.md
```

When the note references local artifacts, require those paths to exist:

```bash
python3 scripts/validate_visual_review_note.py \
  --note research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --require-artifacts
```

## Required Sections

The note must include:

- top-level visual review title
- top-level claim fields
- `## Inputs`
- `## Geometry Review`
- `## Traffic Review`
- `## Quantitative Cross-Checks`
- `## Decision`

The validator rejects blank fields, template placeholders, invalid claim levels, invalid decision values, unsigned reviews, and forbidden wording.

## Template

```text
# <Scene> Visual Review

Date:
Reviewer role:
Scene ID:
Claim level:
Claim wording:
Related readiness report:
Related calibration output:
Related visual artifact:
Forbidden wording:

## Inputs

Scene card path:
Frame manifest JSON path:
Calibration output path:
Visual artifact path:
Homography/stability/sensitivity path:
External baseline output path:

## Geometry Review

Source-frame road points plausible:
BEV road layout plausible:
Near-field alignment:
Far-field alignment:
Horizon/gravity plausible:
Distortion/cropping/resizing noted:
Non-planar road risk noted:

## Traffic Review

Vehicle contact points plausible:
Track overlay plausible:
Lane or curb alignment plausible:
Occlusion/weather/lighting issues noted:

## Quantitative Cross-Checks

Reprojection error reviewed:
Drift metrics reviewed:
Trajectory sensitivity reviewed:
Metric scale status:

## Decision

Accept / revise / reject:
Allowed claim level:
Failure modes:
Required follow-up:
Reviewer signoff:
```

## Claim Rules

| Visual Review State | Allowed Use | Not Allowed |
|---|---|---|
| missing | do not use result for mentor-facing geometry claim | claiming visual plausibility |
| validate pass with unavailable fields | source/synthetic review only | real-scene geometry acceptance |
| validate pass with `--require-artifacts` | evidence that review paths and decisions are complete | replacing numeric validation |
| decision `revise` or `reject` | blocker or failure-mode evidence | accepting the calibration result |
| decision `accept` | supports a claim at the stated level | upgrading beyond available numeric evidence |

Visual review is a required companion to geometry outputs, not a substitute for scene cards, frame manifests, homography outputs, drift metrics, trajectory sensitivity, or external repo attempt notes.
