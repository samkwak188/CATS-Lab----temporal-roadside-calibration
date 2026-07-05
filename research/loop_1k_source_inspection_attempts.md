# Loop 1K Source-Inspection Attempt Notes

Date: 2026-07-05  
Purpose: Apply the repo-attempt validation gate to the top external baselines without overstating local reproduction.

## Scope

This loop inspected primary source pages for three baselines and created validated Level 0 attempt notes:

| Method | Attempt Note | Sources | Current Claim |
|---|---|---|---|
| GeoCalib | `research/results/geocalib_attempt_20260705.md` | https://github.com/cvg/GeoCalib, https://arxiv.org/abs/2409.06704 | source and paper inspected; no local run |
| AnyCalib | `research/results/anycalib_attempt_20260705.md` | https://github.com/javrtg/AnyCalib, https://arxiv.org/abs/2503.12701 | source and paper inspected; no local run |
| deep_vp | `research/results/deep_vp_attempt_20260705.md` | https://github.com/kocurvik/deep_vp, https://arxiv.org/abs/2103.11438 | source and paper inspected; no local run |

## Baseline Readiness Assessment

| Method | Immediate Value | Output Needed | Main Risk | First Empirical Command Class |
|---|---|---|---|---|
| GeoCalib | Modern single-image intrinsic plus gravity baseline | intrinsics, gravity, horizon/grid visual, confidence or uncertainty fields | principal point center assumption can be wrong for cropped CCTV | lightweight inference on 5 to 10 extracted frames |
| AnyCalib | Intrinsic/distortion comparison across camera models | selected-model intrinsics and dense FoV/ray-field output | intrinsic-only result does not solve road-plane pose or scale | same frames as GeoCalib, with model ID recorded |
| deep_vp | Traffic-specific VP and road-plane orientation evidence | heatmap preview, vehicle VPs, focal length, road-plane orientation | pretrained model access and dataset-specific evaluation path | preview heatmap on approved clip or frame folder |

## Claim Control

All three attempt notes are Level 0. They support only this wording:

```text
The official source and paper were inspected and the baseline is queued for controlled local reproduction.
```

They do not support:

```text
The baseline was installed, run, reproduced, benchmarked, or validated locally.
```

## Next Evidence Required

To raise any attempt from Level 0 to a smoke-test or local reproduction claim, collect:

- strict scene card for the input scene
- frame extraction manifest JSON with hashes
- exact external repo commit hash or release tag
- install transcript or environment lock details
- checkpoint/model source and hash
- exact command transcript
- output artifact under `outputs/<method_name>/`
- attempt note passing `scripts/validate_repo_attempt_note.py`
- attempt note passing `scripts/validate_repo_attempt_note.py --require-output` when an output artifact is claimed

## Decision

Do not install or clone these baselines until a real or approved public fixed-roadside frame set exists. The next productive non-data loop is to prepare command wrappers for these notes, but empirical priority remains data acquisition and strict scene registration.
