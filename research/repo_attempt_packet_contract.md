# Repo Attempt Packet Contract

Date: 2026-07-05
Purpose: Define the machine-readable packet required after a first-wave external baseline is prepared or run.

## Scope

This contract applies to first-wave external methods:

- `geocalib`
- `anycalib`
- `deep_vp`

The packet complements the Markdown repo-attempt note. The Markdown note records human-readable command, environment, input, output, metric, and decision details. The JSON packet binds that note to the first-wave readiness packet and checks method-specific output requirements.

## Build Command

Create a packet template before a run, or a completed packet after artifacts exist:

```bash
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --method <geocalib|anycalib|deep_vp> \
  --scene-id <scene> \
  --output-json research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-md research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.md
```

For a completed output-producing attempt, also pass:

```bash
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
  --satisfied-requirement "<minimum output requirement>"
```

Repeat `--record-field` for every method-specific required record field and repeat `--satisfied-requirement` for every readiness minimum-output requirement.

## Validation Commands

Validate structural readiness binding:

```bash
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json
```

Validate a completed output-producing packet:

```bash
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --require-complete
```

The completed gate requires:

- scene-intake bundle path exists
- scene-card path exists
- frame-manifest path exists
- run-plan JSON path exists
- method output JSON exists and is a JSON object
- frame-list path exists
- run manifest exists and records `exit_code=0`
- Markdown repo-attempt note exists and passes `--require-output`
- note repo URL, scene ID, output path, and claim level match the packet
- dependency install approval is concrete
- install status is `installed`, `installed_and_recorded`, or `approved_installed`
- every readiness record field is filled
- every minimum output requirement is marked satisfied
- readiness hash, repo URL, paper URL, claim boundary, source attempt note, required record fields, and minimum output requirements match the current readiness JSON

## Claim Boundary

A template packet is Level 0 planning evidence. It may say that a method has a structured attempt packet, but it must not say the method was installed, run, reproduced, validated locally, or compared.

A completed packet with `--require-complete` passing can support "locally attempted external baseline" language only. Reproduction, superiority, and calibration-quality claims still require comparison against local geometry, visual review, stability, and downstream sensitivity evidence.

