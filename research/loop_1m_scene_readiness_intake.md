# Loop 1M Scene Readiness Intake

Date: 2026-07-05  
Purpose: Build a consolidated readiness report for the first real or approved public fixed-roadside scene.

## Scope

Loop 1M adds an intake gate that audits:

- scene card
- frame manifest
- optional homography annotations
- optional homography outputs
- optional temporal stability output
- optional image-space tracks
- optional trajectory sensitivity output
- first-wave external baseline planning readiness

## New Artifact

`scripts/build_scene_readiness_report.py` writes:

- readiness JSON
- optional readiness Markdown
- lane-level statuses
- maximum current claim level
- missing artifacts for the next claim level
- recommended next commands
- embedded provenance

## Claim Discipline

The report intentionally separates readiness from evidence:

| Current Artifact | Report Interpretation |
|---|---|
| scene card plus frame manifest | scene ingestion readiness, Level 2 ceiling |
| homography annotations | ready to compute geometry, not geometry evidence |
| homography result JSON | single-frame geometry evidence |
| stability result JSON | temporal stability evidence |
| tracks | ready for downstream sensitivity, not downstream result |
| trajectory sensitivity output | downstream sensitivity evidence, but metric claims still need scale |
| external baseline run plan | planning evidence only |

## Regression Coverage

The regression suite creates a local strict scene-card fixture, frame manifest, and homography-point fixture. It verifies:

- scene registration lane is ready
- frame ingestion lane is ready
- homography annotation lane is ready
- single-frame geometry lane remains blocked until a homography output exists
- claim ceiling remains Level 2 for scene ingestion
- Markdown report includes the expected title
- unknown external methods fail fast

## Decision

The first real scene should not move directly from frame extraction to method comparison. It should first pass the readiness report so the team knows which claims are allowed and which artifacts are missing.
