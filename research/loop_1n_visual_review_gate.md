# Loop 1N Visual Review Gate

Date: 2026-07-05  
Purpose: Make BEV, overlay, horizon/gravity, far-field, traffic-cue, and failure-mode inspection auditable.

## Scope

Loop 1N adds a visual-review note contract and validator. It applies to:

- manual homography BEV outputs
- homography overlays
- temporal stability visual artifacts
- GeoCalib horizon/gravity or grid visualizations
- AnyCalib intrinsic/distortion visual diagnostics
- deep_vp heatmaps or vanishing-point visualizations
- downstream track overlays

## New Artifacts

| Artifact | Purpose |
|---|---|
| `scripts/validate_visual_review_note.py` | validates visual-review Markdown notes |
| `data/visual_reviews/visual_review.valid.example.md` | passing fixture |
| `data/visual_reviews/visual_review.invalid.example.md` | failing fixture |
| `research/visual_review_contract.md` | template, rules, and claim boundaries |

## Required Review Topics

The note must cover:

- source-frame road-point plausibility
- BEV road-layout plausibility
- near-field alignment
- far-field alignment
- horizon/gravity plausibility
- distortion, cropping, and resizing notes
- non-planar road risk
- vehicle contact-point plausibility
- track and lane/curb overlay plausibility
- occlusion, weather, and lighting issues
- reprojection, drift, and trajectory-sensitivity cross-checks
- metric scale status
- accept, revise, or reject decision
- reviewer signoff

## Claim Discipline

Visual review is companion evidence. It can support or reject a geometry claim, but it cannot replace:

- strict scene card
- frame manifest
- homography output with provenance
- temporal drift metrics
- trajectory sensitivity
- external repo attempt note
- metric scale evidence

## Regression Coverage

The regression suite verifies:

- visual-review CLI help path
- valid fixture passes
- valid fixture passes with `--require-artifacts`
- invalid fixture fails
- existing calibration research regressions still pass

## Decision

Before any geometry result is used in mentor-facing notes, create and validate a visual-review note. A decision of `revise` or `reject` should block claims until the failure mode is addressed or explicitly scoped out.
