# Scene Intake Bundle Contract

Date: 2026-07-05  
Purpose: Validate the complete evidence bundle required before real-scene calibration work or mentor-facing scene review.

## Scope

This contract sits after access review and before empirical method comparison. It verifies that the scene has not only a scene card, but also approved access, frame provenance, readiness evidence, and optionally a handoff packet.

The bundle gate is stricter than any single artifact validator because it checks cross-artifact consistency.

## Required Validator

```bash
python3 scripts/validate_scene_intake_bundle.py \
  --scene-id <scene_id> \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-card data/scenes/<scene_id>.json \
  --frame-manifest data/frames/<scene_id>/manifest.json \
  --readiness-report research/results/<scene_id>_readiness_report.json \
  --output-json research/results/<scene_id>_intake_bundle.json \
  --output-md research/results/<scene_id>_intake_bundle.md
```

For mentor-facing review, require the handoff packet too:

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

## Checks

The validator requires:

- access review passes `scripts/validate_access_review_note.py --require-approved`
- scene card passes `scripts/validate_scene_card.py --require-storage --strict`
- frame manifest has positive frame count
- frame manifest includes provenance
- frame files exist
- frame SHA256 values match current files
- readiness report is parseable
- readiness report scene ID matches the expected scene ID
- readiness report includes provenance, status, lanes, and claim ceiling
- handoff packet, when required, has `packet_status=ready_for_review`

## Status Values

| Status | Meaning |
|---|---|
| `blocked` | One or more required artifacts or checks failed. |
| `ready_for_scene_work` | Access, scene card, frame manifest, and readiness report are valid. |
| `ready_for_mentor_review` | The bundle is valid and includes a ready handoff packet. |

## Current Project State

No real scene can pass this contract yet because:

- no lab footage has been approved
- RoundaboutHD access review is conditional
- no real scene card exists
- no real frame manifest exists
- no real readiness report exists

This is expected. The contract is now ready for Loop 2A once access approval arrives.
