# First-Wave Baseline Readiness Packets

Date: 2026-07-05
Packet status: ready
Baseline config version: 2026-07-05

## Claim Policy

First-wave method readiness only; no dependency install, local execution, or empirical calibration is proven.

Method claims require:
- scene-intake bundle ready for mentor review
- method run plan generated from real scene artifacts
- local run output with provenance
- run manifest
- validated repo attempt note with --require-output

## Summary

- Method order: geocalib, anycalib, deep_vp
- Source-index status: ready
- First-wave sources: geocalib, anycalib, deep_vp
- Blocked sources in source index: roundabouthd

## Packets

| Method | Packet Status | Execution Status | Main Blockers |
|---|---|---|---|
| GeoCalib | ready_for_scene_specific_planning | blocked_until_scene_and_install | no approved real scene intake bundle; no real frame manifest for this method; external dependencies are not installed or approved; no output-producing repo attempt note |
| AnyCalib | ready_for_scene_specific_planning | blocked_until_scene_and_install | no approved real scene intake bundle; no real frame manifest for this method; external dependencies are not installed or approved; no output-producing repo attempt note |
| deep_vp | ready_for_scene_specific_planning | blocked_until_scene_and_install | no approved real scene intake bundle; no real frame manifest for this method; external dependencies are not installed or approved; no output-producing repo attempt note |

## GeoCalib

- Method ID: geocalib
- Source decision: run_first_after_real_frames
- Claim boundary: Intrinsics and gravity evidence only unless paired with road-plane homography, pose, or map evidence.
- Source boundary: Intrinsics and gravity evidence only unless paired with road-plane homography, pose, map, or metric-scale evidence.
- Sources: https://github.com/cvg/GeoCalib, https://arxiv.org/abs/2409.06704

### Minimum Output Requirements

- output JSON from scripts/run_external_baseline.py
- camera model used for inference
- intrinsics or focal/FoV representation
- gravity, horizon, or up-vector output when available
- confidence or uncertainty output when available
- frame list and frame hashes
- repo commit hash and checkpoint/model hash
- validated repo attempt note with --require-output

### Required Record Fields

- repo commit hash
- Python and PyTorch versions
- checkpoint/model source and hash
- camera model
- shared intrinsics setting
- intrinsics
- gravity or horizon output
- confidence or uncertainty output when available

### Command Templates

#### scene_intake

```bash
python3 scripts/plan_post_approval_scene_workflow.py --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-id <scene> --storage-path data/raw_videos/<scene>.mp4 --output-json research/results/<scene>_post_approval_workflow_plan.json --output-md research/results/<scene>_post_approval_workflow_plan.md
python3 scripts/validate_scene_intake_bundle.py --scene-id <scene> --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --readiness-report research/results/<scene>_readiness_report.json --handoff-packet research/results/<scene>_handoff_packet.json --require-handoff --output-json research/results/<scene>_intake_bundle.json --output-md research/results/<scene>_intake_bundle.md
```

#### method_plan

```bash
python3 scripts/plan_external_baseline_run.py --method geocalib --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --plan-json research/results/<scene>_geocalib_run_plan.json --plan-md research/results/<scene>_geocalib_run_plan.md
```

#### setup

```bash
git clone https://github.com/cvg/GeoCalib.git external/GeoCalib
cd external/GeoCalib
python3 -m pip install -e .
```

#### run

```bash
python3 scripts/run_external_baseline.py --method geocalib --frame-manifest {frame_manifest} --output-dir {output_dir} --output-json {output_dir}/geocalib_results.json --camera-model pinhole --shared-intrinsics
```

#### record_and_validate

```bash
python3 scripts/record_run_manifest.py --output research/run_manifests/<scene>_<method>_external_attempt_manifest.json --command "<exact command>" --exit-code <exit_code> --inputs <inputs> --outputs <outputs> --notes "<method> external baseline attempt"
python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md
python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md --require-output
```


## AnyCalib

- Method ID: anycalib
- Source decision: run_second_after_geocalib
- Claim boundary: Intrinsic and distortion evidence only unless paired with road-plane homography, pose, or map evidence.
- Source boundary: Intrinsic and distortion evidence only unless paired with extrinsic, road-plane, map, or metric-scale evidence.
- Sources: https://github.com/javrtg/AnyCalib, https://arxiv.org/abs/2503.12701

### Minimum Output Requirements

- output JSON from scripts/run_external_baseline.py
- AnyCalib model ID
- selected camera model
- intrinsics for the selected model
- FoV field, ray field, or tangent-coordinate output when available
- frame list and frame hashes
- repo commit hash and checkpoint/model hash
- validated repo attempt note with --require-output

### Required Record Fields

- repo commit hash
- Python and PyTorch versions
- checkpoint/model source and hash
- AnyCalib model ID
- selected camera model
- intrinsics
- FoV or ray-field output when available

### Command Templates

#### scene_intake

```bash
python3 scripts/plan_post_approval_scene_workflow.py --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-id <scene> --storage-path data/raw_videos/<scene>.mp4 --output-json research/results/<scene>_post_approval_workflow_plan.json --output-md research/results/<scene>_post_approval_workflow_plan.md
python3 scripts/validate_scene_intake_bundle.py --scene-id <scene> --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --readiness-report research/results/<scene>_readiness_report.json --handoff-packet research/results/<scene>_handoff_packet.json --require-handoff --output-json research/results/<scene>_intake_bundle.json --output-md research/results/<scene>_intake_bundle.md
```

#### method_plan

```bash
python3 scripts/plan_external_baseline_run.py --method anycalib --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --plan-json research/results/<scene>_anycalib_run_plan.json --plan-md research/results/<scene>_anycalib_run_plan.md
```

#### setup

```bash
git clone https://github.com/javrtg/AnyCalib.git external/AnyCalib
cd external/AnyCalib
python3 -m pip install -e .
```

#### run

```bash
python3 scripts/run_external_baseline.py --method anycalib --frame-manifest {frame_manifest} --output-dir {output_dir} --output-json {output_dir}/anycalib_results.json --anycalib-model-id anycalib_pinhole --camera-model pinhole
```

#### record_and_validate

```bash
python3 scripts/record_run_manifest.py --output research/run_manifests/<scene>_<method>_external_attempt_manifest.json --command "<exact command>" --exit-code <exit_code> --inputs <inputs> --outputs <outputs> --notes "<method> external baseline attempt"
python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md
python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md --require-output
```


## deep_vp

- Method ID: deep_vp
- Source decision: run_preview_after_intrinsics_baselines
- Claim boundary: Traffic-specific vanishing-point evidence only; full calibration claims require a successful preview or evaluation artifact plus comparison to local geometry.
- Source boundary: Traffic VP evidence only until outputs are compared against manual homography and visual review on the same scene.
- Sources: https://github.com/kocurvik/deep_vp, https://arxiv.org/abs/2103.11438

### Minimum Output Requirements

- output JSON from scripts/run_external_baseline.py or method-specific preview command
- pretrained model source and hash
- input frame folder or video path
- vanishing point or heatmap artifact
- focal length and road-plane orientation output if produced
- stdout/stderr or failure note if preview script fails
- frame list and frame hashes
- validated repo attempt note with --require-output

### Required Record Fields

- repo commit hash
- Python version and package versions
- pretrained model source and hash
- input video or frame folder
- vanishing point or heatmap output
- focal length and road-plane orientation output if produced

### Command Templates

#### scene_intake

```bash
python3 scripts/plan_post_approval_scene_workflow.py --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-id <scene> --storage-path data/raw_videos/<scene>.mp4 --output-json research/results/<scene>_post_approval_workflow_plan.json --output-md research/results/<scene>_post_approval_workflow_plan.md
python3 scripts/validate_scene_intake_bundle.py --scene-id <scene> --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --readiness-report research/results/<scene>_readiness_report.json --handoff-packet research/results/<scene>_handoff_packet.json --require-handoff --output-json research/results/<scene>_intake_bundle.json --output-md research/results/<scene>_intake_bundle.md
```

#### method_plan

```bash
python3 scripts/plan_external_baseline_run.py --method deep_vp --scene-card data/scenes/<scene>.json --frame-manifest data/frames/<scene>/manifest.json --plan-json research/results/<scene>_deep_vp_run_plan.json --plan-md research/results/<scene>_deep_vp_run_plan.md
```

#### setup

```bash
git clone https://github.com/kocurvik/deep_vp.git external/deep_vp
download pretrained model using the official repo instructions
record pretrained model path and hash before inference
```

#### run

```bash
python3 scripts/run_external_baseline.py --method deep_vp --frame-manifest {frame_manifest} --output-dir {output_dir} --output-json {output_dir}/deep_vp_preview_results.json --repo-dir external/deep_vp
```

#### record_and_validate

```bash
python3 scripts/record_run_manifest.py --output research/run_manifests/<scene>_<method>_external_attempt_manifest.json --command "<exact command>" --exit-code <exit_code> --inputs <inputs> --outputs <outputs> --notes "<method> external baseline attempt"
python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md
python3 scripts/validate_repo_attempt_note.py --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md --require-output
```

