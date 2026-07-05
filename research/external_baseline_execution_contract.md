# External Baseline Execution Contract

Date: 2026-07-05  
Purpose: Define how first-wave external calibration baselines are planned, run, recorded, and claim-controlled.

## Scope

This contract applies to the first three external baselines:

| Method ID | Method | Source | Role |
|---|---|---|---|
| `geocalib` | GeoCalib | https://github.com/cvg/GeoCalib | modern intrinsics plus gravity baseline |
| `anycalib` | AnyCalib | https://github.com/javrtg/AnyCalib | model-agnostic intrinsic/distortion baseline |
| `deep_vp` | deep_vp | https://github.com/kocurvik/deep_vp | traffic-specific vehicle vanishing point baseline |

The machine-readable configuration is `data/external_baselines/first_wave_baselines.json`.

## Readiness Packet Gate

Before dependency setup or scene-specific run planning, generate the first-wave readiness packets:

```bash
python3 scripts/build_first_wave_readiness_packets.py \
  --source-index research/results/external_source_index_<YYYYMMDD>.json \
  --baseline-config data/external_baselines/first_wave_baselines.json \
  --output-json research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --output-md research/results/first_wave_baseline_readiness_<YYYYMMDD>.md
```

The readiness packets define minimum output requirements for GeoCalib, AnyCalib, and deep_vp. They are planning evidence only and do not prove dependency installation, local execution, or calibration quality.

## Required Input Gate

External baselines may be planned only after these inputs exist:

- strict scene card
- frame extraction manifest JSON
- extracted frame files listed by the manifest
- frame file hashes in the manifest

Preflight command:

```bash
python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene>.json \
  --require-storage \
  --strict
```

## Run-Plan Command

Generate a method-specific plan before cloning, installing, or running an external repository:

```bash
python3 scripts/plan_external_baseline_run.py \
  --method geocalib \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --plan-json research/results/<scene>_geocalib_run_plan.json \
  --plan-md research/results/<scene>_geocalib_run_plan.md
```

The plan writes:

- JSON run plan with embedded provenance
- optional Markdown run plan
- `outputs/<method>/<scene>/frame_list.txt`
- expected output paths
- setup, run, manifest, and repo-attempt validation commands

## Dry-Run Command

Use dry-run mode to verify input paths and provenance wiring before installing a heavy repository:

```bash
python3 scripts/run_external_baseline.py \
  --method geocalib \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-dir outputs/geocalib/<scene> \
  --output-json outputs/geocalib/<scene>/geocalib_dry_run.json \
  --dry-run
```

Dry-run output is not calibration output. It proves only that the frame manifest, output directory, frame list, and provenance writer are functioning.

## Execution Command

After installing a baseline and recording repo commit/checkpoint hashes, run the method through `scripts/run_external_baseline.py` or a method-specific command recorded in the attempt note.

GeoCalib example:

```bash
python3 scripts/run_external_baseline.py \
  --method geocalib \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-dir outputs/geocalib/<scene> \
  --output-json outputs/geocalib/<scene>/geocalib_results.json \
  --camera-model pinhole \
  --shared-intrinsics
```

AnyCalib example:

```bash
python3 scripts/run_external_baseline.py \
  --method anycalib \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-dir outputs/anycalib/<scene> \
  --output-json outputs/anycalib/<scene>/anycalib_results.json \
  --anycalib-model-id anycalib_pinhole \
  --camera-model pinhole
```

deep_vp preview example:

```bash
python3 scripts/run_external_baseline.py \
  --method deep_vp \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-dir outputs/deep_vp/<scene> \
  --output-json outputs/deep_vp/<scene>/deep_vp_preview_results.json \
  --repo-dir external/deep_vp
```

## Required Output Gate

For every output-producing external attempt, collect:

- external repo commit hash or release tag
- dependency versions
- checkpoint/model source
- checkpoint/model hash
- exact command
- output JSON under `outputs/<method>/<scene>/`
- run manifest under `research/run_manifests/`
- repo attempt note under `research/results/`
- repo attempt packet under `research/results/`
- attempt note validation result
- attempt packet validation result

Validation commands:

```bash
python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md

python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md \
  --require-output

python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --method <geocalib|anycalib|deep_vp> \
  --scene-id <scene> \
  --scene-intake-bundle research/results/<scene>_intake_bundle.json \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --run-plan-json research/results/<scene>_<method>_run_plan.json \
  --result-json outputs/<method>/<scene>/<result>.json \
  --frame-list outputs/<method>/<scene>/frame_list.txt \
  --run-manifest research/run_manifests/<scene>_<method>_external_attempt_manifest.json \
  --attempt-note research/results/<scene>_<method>_attempt_<YYYYMMDD>.md \
  --dependency-install-approval <approval-record> \
  --install-status installed_and_recorded \
  --record-field "<required field>=<value>" \
  --satisfied-requirement "<minimum output requirement>" \
  --output-json research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-md research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.md

python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --require-complete
```

## Comparison Readiness Gate

Before comparing external outputs against local controls or using them in mentor-facing method rankings, build and validate the comparison-readiness report:

```bash
python3 scripts/build_comparison_readiness_report.py \
  --scene-id <scene> \
  --scene-intake-bundle research/results/<scene>_intake_bundle.json \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --readiness-report research/results/<scene>_readiness_report.json \
  --handoff-packet research/results/<scene>_handoff_packet.json \
  --visual-review research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --homography-points data/annotations/<scene>.json \
  --homography-results outputs/homography/<scene>_reference.json \
  --stability-result outputs/homography/<scene>_stability.json \
  --trajectory-sensitivity outputs/trajectory_sensitivity/<scene>_sensitivity.json \
  --result-summary research/results/<scene>_comparison_summary.md \
  --repo-attempt-packets research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-json research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --output-md research/results/<scene>_comparison_readiness_<YYYYMMDD>.md

python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --require-comparison
```

This report checks same-frame comparability by requiring each listed repo-attempt packet to use the same frame manifest as the comparison report.

## Claim Rules

| Evidence | Allowed Wording | Forbidden Wording |
|---|---|---|
| source-inspection note only | source inspected; candidate queued | installed, run, reproduced |
| run plan only | run plan generated; preflight path defined | attempted, benchmarked |
| dry-run output only | input and provenance path checked | calibration output, method result |
| output JSON plus run manifest plus completed repo-attempt packet | locally attempted | reproduced, validated, superior |
| output plus completed comparison-readiness report | baseline comparison evidence | full traffic calibration unless scale, pose, and downstream metrics support it |

This contract keeps external repo work useful without inflating source review or dry-run evidence into empirical claims.
