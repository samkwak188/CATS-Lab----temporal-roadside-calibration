# Loop 1R: Scene Intake Bundle Gate

Date: 2026-07-05  
Status: implemented, regression-tested, no real scene registered

## Objective

Loop 1R converts the future Loop 2A entry condition into a single executable gate. Earlier loops added access review, scene-card validation, frame extraction manifests, readiness reports, visual review, and handoff packets. This loop verifies that those artifacts can be checked together as a coherent bundle.

The key risk addressed here is cross-artifact drift: an access review may be conditional, a scene card may exist without approved access, a frame manifest may not have hashes, or a readiness report may refer to a different scene. The bundle validator catches those failures before empirical calibration claims start.

## Implemented Artifacts

- `scripts/validate_scene_intake_bundle.py`
- `research/scene_intake_bundle_contract.md`
- updates to `scripts/run_regression_checks.py`

## Bundle Requirements

The validator checks:

| Artifact | Required Check |
|---|---|
| access review | must pass `scripts/validate_access_review_note.py --require-approved` |
| scene card | must pass `scripts/validate_scene_card.py --require-storage --strict` |
| frame manifest | positive frame count, provenance, existing frame files, matching SHA256 values |
| readiness report | parseable JSON, matching scene ID, provenance, overall status, lanes, and claim ceiling |
| handoff packet | optional, or required with `--require-handoff`; must be `ready_for_review` when required |

## Regression Coverage

Regression now constructs a complete synthetic approved bundle:

- approved access-review Markdown note
- strict scene-card JSON
- source storage file with SHA256
- frame manifest with provenance and frame hashes
- generated readiness report
- generated handoff packet
- validated intake bundle JSON and Markdown

Regression also runs a blocked case using the current RoundaboutHD access review. That case must fail because RoundaboutHD is conditional, not approved.

## Current Result

The synthetic bundle reaches `ready_for_mentor_review`.

The current real/public path remains blocked:

- `research/results/roundabouthd_access_review_20260705.md` passes structural validation
- the same review fails `--require-approved`
- therefore a RoundaboutHD scene-intake bundle cannot pass yet

## Future Goal Setup

Future goal: **Loop 2A: First Real Scene Registration and Readiness Packet**

Entry condition:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --require-approved
```

Exit condition:

```bash
python3 scripts/validate_scene_intake_bundle.py \
  --scene-id <scene_id> \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-card data/scenes/<scene_id>.json \
  --frame-manifest data/frames/<scene_id>/manifest.json \
  --readiness-report research/results/<scene_id>_readiness_report.json \
  --handoff-packet research/results/<scene_id>_handoff_packet.json \
  --require-handoff \
  --output-json research/results/<scene_id>_intake_bundle.json \
  --output-md research/results/<scene_id>_intake_bundle.md
```

## Verification

Verification commands:

```bash
python3 scripts/validate_scene_intake_bundle.py --help
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/validate_scene_intake_bundle.py scripts/run_regression_checks.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

Claim status after Loop 1R:

- Source/access research: unchanged.
- Local tooling: Level 1, bundle gate regression-tested.
- Real-scene ingestion: not achieved.
- Calibration evidence: not achieved.
