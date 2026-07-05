# External Repo Attempt Templates

Date: 2026-07-04  
Purpose: Standardize attempts to run external calibration baselines.

## Attempt Note Template

Create one note per attempt under `research/results/`, named:

```text
<method>_attempt_<YYYYMMDD>.md
```

Validate every attempt note before using it as evidence:

```bash
python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<method>_attempt_<YYYYMMDD>.md
```

When the note claims a local output artifact, require that artifact to exist:

```bash
python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<method>_attempt_<YYYYMMDD>.md \
  --require-output
```

For first-wave GeoCalib, AnyCalib, or deep_vp attempts, also create and validate a machine-readable repo-attempt packet:

```bash
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --method <geocalib|anycalib|deep_vp> \
  --scene-id <scene> \
  --output-json research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-md research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.md

python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json
```

After an output-producing attempt, the packet must pass:

```bash
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --require-complete
```

The packet contract is `research/repo_attempt_packet_contract.md`. A Markdown note alone is not sufficient to move a first-wave method to locally attempted.

Template:

```text
# <Method> Attempt

Date:
Owner role:
Repo URL:
Commit hash / tag:
Paper:
Evidence ledger ID:
Claim level:
Claim wording:
Artifacts missing for next claim level:
Forbidden wording:

## Environment

OS:
Python:
CUDA/GPU:
Install command:
Package versions:
Checkpoint/model source:
Checkpoint/model hash:

## Input

Scene ID:
Scene card path:
Scene card validation command/result:
Frame manifest JSON path:
Frame paths:
Image dimensions:
Preprocessing:

## Command

```bash
<exact command>
```

## Output

Output path:
Output schema:
Runtime:
Exit code:
Stdout/stderr path or summary:

## Metrics

Intrinsic output:
Gravity/horizon output:
VP output:
Homography/pose output:
Uncertainty/confidence:
Visual output:

## Decision

Success / failure:
Failure mode:
Next action:
Keep / defer / discard:
```

## Validation Contract

The validator is intentionally strict about evidence shape and intentionally tolerant of explicit source-inspection states.

Required structure:

- top-level title containing `Attempt`
- all top-level claim fields in the template
- `## Environment`, `## Input`, `## Command`, `## Output`, `## Metrics`, and `## Decision`
- a fenced `bash` block under `## Command`
- claim level as an integer from 0 to 8
- repository URL beginning with `https://`
- for first-wave methods, a JSON repo-attempt packet bound to the readiness packet

Errors:

- blank fields
- template placeholders such as `<exact command>`
- missing sections or duplicate sections
- invalid claim level
- forbidden wording appearing outside the `Forbidden wording` field

Warnings:

- explicit non-run states such as `not_run_source_inspection_only`
- explicit unavailable states such as `not_applicable`, `not_available`, or `none`

These warnings are allowed for source-inspection notes, but a note with warnings cannot support a local reproduction claim. Example fixtures live under `data/repo_attempts/`.

## Priority-Specific Notes

### GeoCalib

- Record camera model: `pinhole`, `simple_radial`, `radial`, or `simple_divisional`.
- Record whether `shared_intrinsics=True` is used across frames.
- Save horizon/grid visualization if available.

### AnyCalib

- Record model ID: `anycalib_pinhole`, `anycalib_gen`, `anycalib_dist`, or `anycalib_edit`.
- Record selected camera model for fitting.
- Treat output as intrinsic/distortion evidence, not complete road-plane calibration.

### Perspective Fields

- Save perspective-field visualization.
- Record roll, pitch, vertical FoV, and principal point if produced.
- Use as a diagnostic comparison to GeoCalib, not a traffic-specific method.

### deep_vp

- Record pretrained model source and hash.
- Record whether preview heatmap or full Brno-style evaluation was run.
- Compare predicted vanishing points with manual road-line or homography cues.

### SOFI / CTRL-C

- Record line segment extraction requirements.
- Record dataset assumptions: Google Street View, Horizon Line in the Wild, Holicity, or other.
- Use as line-transformer reference for TLCalib-style future work.
