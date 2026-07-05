# Scene Card Generation Contract

Date: 2026-07-05  
Purpose: Generate a first-pass scene card from an approved access review without bypassing strict validation.

## Scope

This contract applies after a public or lab access review passes:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --require-approved
```

The generator refuses conditional access reviews. It can create:

- a strict-ready scene-card candidate when an approved local source file and checksum are available
- a draft scene card when access is approved but storage/checksum are not yet available

Draft scene cards are not valid for frame extraction, calibration, or claims.

## Generator

```bash
python3 scripts/build_scene_card_from_access_review.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene_id> \
  --storage-path /path/to/approved/source.mp4 \
  --output-card data/scenes/<scene_id>.json \
  --output-plan-json research/results/<scene_id>_scene_card_plan.json \
  --output-plan-md research/results/<scene_id>_scene_card_plan.md
```

If `--storage-path` points to a file, the generator computes `sha256:<digest>` automatically. If no storage path is supplied, it writes a draft card with `unknown` storage and checksum fields and records `draft_pending_storage` in the registration plan.

## Required Follow-Up

For strict-ready scene cards:

```bash
python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene_id>.json \
  --require-storage \
  --strict
```

Only after strict validation passes may the workflow proceed to frame extraction, readiness report, handoff packet, and scene-intake bundle validation.

## Current RoundaboutHD State

RoundaboutHD access review is conditional and intentionally fails `--require-approved`. Therefore the generator must not produce a RoundaboutHD scene card yet.
