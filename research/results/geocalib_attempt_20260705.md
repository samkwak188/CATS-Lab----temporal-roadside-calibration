# GeoCalib Source Inspection Attempt

Date: 2026-07-05
Owner role: Repo runner
Repo URL: https://github.com/cvg/GeoCalib
Commit hash / tag: not_cloned_source_only_2026-07-05
Paper: https://arxiv.org/abs/2409.06704
Evidence ledger ID: D03, D04
Claim level: 0
Claim wording: GeoCalib official source and paper were inspected as a candidate baseline; no local clone, installation, checkpoint download, or inference run has been performed.
Artifacts missing for next claim level: local clone, exact commit hash, installed environment, checkpoint/model hash, strict scene card, frame manifest JSON, command transcript, output artifact, and metrics summary
Forbidden wording: GeoCalib was reproduced locally

## Environment

OS: not_run_source_inspection_only
Python: source states Python >= 3.9 for the inference package
CUDA/GPU: not_run_source_inspection_only
Install command: source-documented candidate is git clone https://github.com/cvg/GeoCalib.git && cd GeoCalib; python -m pip install -e .
Package versions: not_run_source_inspection_only
Checkpoint/model source: source indicates public code and trained models; no checkpoint was downloaded locally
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
Output schema: expected source-level outputs are camera intrinsics, gravity direction, horizon/grid diagnostics, and uncertainty-like confidence fields when available
Runtime: not_run_source_inspection_only
Exit code: not_run_source_inspection_only
Stdout/stderr path or summary: source inspection only; no command transcript exists

## Metrics

Intrinsic output: not_run_source_inspection_only
Gravity/horizon output: not_run_source_inspection_only
VP output: not_applicable
Homography/pose output: not_applicable
Uncertainty/confidence: source indicates uncertainty/confidence support; no local value exists
Visual output: not_run_source_inspection_only

## Decision

Success / failure: success_source_inspection_only
Failure mode: no strict-registered fixed-roadside frame set and no dependency install approval
Next action: after scene registration, run GeoCalib on 5 to 10 extracted frames and compare shared-intrinsics stability against manual homography and trajectory sensitivity outputs
Keep / defer / discard: keep

## Source Notes

- Official repo inspected on 2026-07-05.
- The source describes single-image calibration for camera intrinsics and gravity direction.
- The source documents pinhole, simple radial, radial, and simple divisional camera-model options.
- The source states the principal point is assumed at the image center, which is a risk for cropped or transformed CCTV footage.
- The source documents multi-image calibration with shared intrinsics, making it relevant for fixed-roadside frame batches.
