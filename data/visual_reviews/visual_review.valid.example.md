# Template Scene Visual Review

Date: 2026-07-05
Reviewer role: Geometry verifier
Scene ID: template_scene
Claim level: 1
Claim wording: Synthetic visual-review fixture validates the note structure only; no real calibration is claimed.
Related readiness report: not_applicable
Related calibration output: outputs/homography/template_homography.json
Related visual artifact: not_applicable
Forbidden wording: real scene calibration accepted

## Inputs

Scene card path: data/scenes/scene_card.template.json
Frame manifest JSON path: not_applicable
Calibration output path: outputs/homography/template_homography.json
Visual artifact path: not_applicable
Homography/stability/sensitivity path: outputs/homography/template_synthetic_drift_stability.json
External baseline output path: not_applicable

## Geometry Review

Source-frame road points plausible: yes_for_synthetic_fixture
BEV road layout plausible: yes_for_synthetic_fixture
Near-field alignment: not_reviewed
Far-field alignment: not_reviewed
Horizon/gravity plausible: not_applicable
Distortion/cropping/resizing noted: synthetic fixture has no distortion review
Non-planar road risk noted: synthetic fixture has no road-plane risk

## Traffic Review

Vehicle contact points plausible: not_applicable
Track overlay plausible: not_applicable
Lane or curb alignment plausible: not_reviewed
Occlusion/weather/lighting issues noted: synthetic fixture has no weather review

## Quantitative Cross-Checks

Reprojection error reviewed: template homography reprojection is near zero in regression outputs
Drift metrics reviewed: synthetic drift fixture exists
Trajectory sensitivity reviewed: synthetic trajectory sensitivity exists
Metric scale status: arbitrary synthetic units only

## Decision

Accept / revise / reject: accept
Allowed claim level: 1
Failure modes: synthetic fixture only, no real scene evidence
Required follow-up: apply this note structure to a real scene visual artifact
Reviewer signoff: geometry_verifier_fixture
