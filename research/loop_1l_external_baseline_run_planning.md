# Loop 1L External Baseline Run Planning

Date: 2026-07-05  
Purpose: Turn first-wave external baseline reproduction from loose instructions into generated, provenance-backed run plans.

## Scope

Loop 1L covers:

- GeoCalib
- AnyCalib
- deep_vp

The loop does not install, clone, download checkpoints, or run these external repositories. It creates the planning and dry-run layer that must precede an empirical attempt.

## New Artifacts

| Artifact | Purpose |
|---|---|
| `data/external_baselines/first_wave_baselines.json` | machine-readable source, setup, run, output, and claim-boundary config |
| `scripts/plan_external_baseline_run.py` | generates method-specific JSON/Markdown run plans from a scene card and frame manifest |
| `scripts/run_external_baseline.py` | dry-runs input/provenance wiring and provides a controlled entry point for future external baseline execution |
| `research/external_baseline_execution_contract.md` | defines input gates, dry-run rules, output gates, and claim language |

## Why This Matters

External repositories are high-risk sources of accidental overclaiming. A cloned repo, a demo notebook, or a dry-run can easily be mistaken for a reproduced method. This loop separates:

| Artifact | Evidence Type | Claim Level |
|---|---|---:|
| source-inspection note | source checked | 0 |
| generated run plan | pre-execution command contract | 0 |
| dry-run JSON | input and provenance path checked | 1 at most |
| output JSON plus run manifest and validated attempt note | local attempt | depends on metrics |
| output plus comparison to manual geometry and downstream sensitivity | baseline comparison | depends on scene evidence |

## Run-Plan Inputs

The plan generator requires:

- strict scene card
- frame manifest JSON
- extracted frames listed by the manifest
- frame file hashes
- method ID from `data/external_baselines/first_wave_baselines.json`

It rejects placeholder scene-card fields and stale frame paths.

## First-Wave Method Contracts

| Method | Method ID | Planned Output | Claim Boundary |
|---|---|---|---|
| GeoCalib | `geocalib` | `outputs/geocalib/<scene>/geocalib_results.json` | intrinsics plus gravity only unless paired with road-plane evidence |
| AnyCalib | `anycalib` | `outputs/anycalib/<scene>/anycalib_results.json` | intrinsic/distortion evidence only unless paired with road-plane evidence |
| deep_vp | `deep_vp` | `outputs/deep_vp/<scene>/deep_vp_preview_results.json` | traffic VP evidence only until calibration output is compared against local geometry |

## Verification Summary

Regression checks now create concrete local fixtures and verify that:

- GeoCalib, AnyCalib, and deep_vp plans are generated successfully.
- each plan includes embedded provenance.
- each plan writes a frame list.
- plan Markdown files include the expected run-plan title.
- `scripts/run_external_baseline.py --dry-run` writes a provenance-backed JSON output.
- existing homography, scene-card, repo-attempt, trajectory, and summarizer checks still pass.

## Decision

Loop 1L makes the next empirical loop safer and faster, but it does not remove the data blocker. The next empirical requirement remains a strict-registered real or approved public fixed-roadside scene.
