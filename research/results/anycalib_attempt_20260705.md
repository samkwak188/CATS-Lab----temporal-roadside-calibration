# AnyCalib Source Inspection Attempt

Date: 2026-07-05
Owner role: Repo runner
Repo URL: https://github.com/javrtg/AnyCalib
Commit hash / tag: not_cloned_source_only_2026-07-05
Paper: https://arxiv.org/abs/2503.12701
Evidence ledger ID: D05, D06
Claim level: 0
Claim wording: AnyCalib official source and paper were inspected as a candidate intrinsic/distortion baseline; no local clone, installation, checkpoint download, or inference run has been performed.
Artifacts missing for next claim level: local clone, exact commit hash, installed environment, checkpoint/model hash, strict scene card, frame manifest JSON, command transcript, output artifact, camera-model selection, and metrics summary
Forbidden wording: AnyCalib was reproduced locally

## Environment

OS: not_run_source_inspection_only
Python: source states Python >= 3.10 and PyTorch
CUDA/GPU: source minimal example uses CUDA device; local GPU availability was not tested
Install command: source-documented candidate is git clone https://github.com/javrtg/AnyCalib.git && cd AnyCalib; pip install -e .
Package versions: not_run_source_inspection_only
Checkpoint/model source: source documents pretrained model usage and optional Hugging Face loading; no checkpoint was downloaded locally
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
Output schema: expected source-level outputs are selected-model intrinsics and dense FoV/ray-field predictions
Runtime: not_run_source_inspection_only
Exit code: not_run_source_inspection_only
Stdout/stderr path or summary: source inspection only; no command transcript exists

## Metrics

Intrinsic output: not_run_source_inspection_only
Gravity/horizon output: not_applicable
VP output: not_applicable
Homography/pose output: not_applicable
Uncertainty/confidence: not_applicable
Visual output: not_run_source_inspection_only

## Decision

Success / failure: success_source_inspection_only
Failure mode: no strict-registered fixed-roadside frame set and no dependency install approval
Next action: after GeoCalib or manual baseline setup, run AnyCalib on the same frame batch with explicit model ID and camera-model selection recorded
Keep / defer / discard: keep

## Source Notes

- Official repo inspected on 2026-07-05.
- The source frames AnyCalib as model-agnostic single-view camera calibration from in-the-wild images.
- The source documents model IDs for pinhole, general, distortion-focused, and edited-image cases.
- The paper describes dense ray/FoV representation for recovering intrinsics across multiple camera models.
- Treat AnyCalib as intrinsic and distortion evidence; it does not by itself produce a road-plane homography or traffic scene scale.
