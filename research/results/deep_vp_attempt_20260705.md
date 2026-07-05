# deep_vp Source Inspection Attempt

Date: 2026-07-05
Owner role: Repo runner
Repo URL: https://github.com/kocurvik/deep_vp
Commit hash / tag: not_cloned_source_only_2026-07-05
Paper: https://arxiv.org/abs/2103.11438
Evidence ledger ID: T02, T03
Claim level: 0
Claim wording: deep_vp official source and paper were inspected as the first traffic-specific vanishing-point baseline; no local clone, installation, pretrained model download, or inference run has been performed.
Artifacts missing for next claim level: local clone, exact commit hash, installed environment, pretrained model hash, strict scene card, frame manifest JSON or video path, preview command transcript, output heatmap or calibration file, and metrics summary
Forbidden wording: deep_vp was reproduced locally

## Environment

OS: not_run_source_inspection_only
Python: not_verified_from_repo_source
CUDA/GPU: not_run_source_inspection_only
Install command: not_verified_from_repo_source
Package versions: not_run_source_inspection_only
Checkpoint/model source: source points to a pretrained model download; no model was downloaded locally
Checkpoint/model hash: not_downloaded_source_only

## Input

Scene ID: none
Scene card path: not_applicable
Scene card validation command/result: not_applicable
Frame manifest JSON path: not_applicable
Frame paths: not_applicable
Image dimensions: not_applicable
Preprocessing: not_applicable

## Command

```bash
not_run_source_inspection_only
```

## Output

Output path: not_applicable
Output schema: expected source-level outputs are heatmap preview, vehicle-associated vanishing points, focal-length estimate, and road-plane orientation in the full evaluation path
Runtime: not_run_source_inspection_only
Exit code: not_run_source_inspection_only
Stdout/stderr path or summary: source inspection only; no command transcript exists

## Metrics

Intrinsic output: not_run_source_inspection_only
Gravity/horizon output: not_applicable
VP output: not_run_source_inspection_only
Homography/pose output: not_run_source_inspection_only
Uncertainty/confidence: not_applicable
Visual output: not_run_source_inspection_only

## Decision

Success / failure: success_source_inspection_only
Failure mode: no traffic clip or frame folder, no pretrained model hash, and no BrnoCompSpeed/BrnoCarPark dataset path
Next action: run preview heatmap on an approved traffic clip or extracted frame folder before attempting full Brno-style evaluation
Keep / defer / discard: keep

## Source Notes

- Official repo inspected on 2026-07-05.
- The source is traffic-specific and targets vehicle-associated vanishing point detection.
- The source documents a preview command for a video or image folder after downloading a pretrained model.
- Full evaluation requires BrnoCompSpeed and BrnoCarPark paths plus object-detection preprocessing.
- This is the best first traffic-specific learned baseline after manual geometry, GeoCalib, and AnyCalib have run on the same frames.
