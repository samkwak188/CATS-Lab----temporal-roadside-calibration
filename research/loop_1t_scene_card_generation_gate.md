# Loop 1T: Scene Card Generation Gate

Date: 2026-07-05  
Status: implemented, regression-tested, no real scene card created

## Objective

Loop 1T adds a post-approval scene-card generator. The goal is to make the future transition from approved access review to scene-card registration reproducible, while still blocking conditional data sources such as the current RoundaboutHD review.

## Implemented Artifacts

- `scripts/build_scene_card_from_access_review.py`
- `research/scene_card_generation_contract.md`
- regression coverage in `scripts/run_regression_checks.py`

## Behavior

The generator:

- requires the access review to pass `scripts/validate_access_review_note.py --require-approved`
- refuses conditional reviews
- maps access-review fields into the canonical scene-card schema
- computes a SHA256 checksum automatically when `--storage-path` points to a file
- writes a registration plan JSON/Markdown when requested
- marks cards without storage/checksum as `draft_pending_storage`

## Regression Coverage

Regression verifies:

- a synthetic approved access review plus source file generates a strict-ready scene card
- the generated strict-ready scene card passes `scripts/validate_scene_card.py --require-storage --strict`
- an approved review without storage generates a non-strict draft with `draft_pending_storage`
- the current conditional RoundaboutHD access review is rejected and no scene card is generated

## Current Result

No real scene card has been created. This is correct because:

- RoundaboutHD remains conditional
- no lab footage approval exists
- no approved storage path or checksum exists

## Future Goal Setup

After mentor/data-steward approval, the next Loop 2A command sequence is:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --require-approved

python3 scripts/build_scene_card_from_access_review.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene_id> \
  --storage-path /path/to/approved/source.mp4 \
  --output-card data/scenes/<scene_id>.json \
  --output-plan-json research/results/<scene_id>_scene_card_plan.json \
  --output-plan-md research/results/<scene_id>_scene_card_plan.md

python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene_id>.json \
  --require-storage \
  --strict
```

Then proceed to frame extraction, readiness report, handoff packet, and scene-intake bundle validation.

## Verification

Verification commands:

```bash
python3 scripts/build_scene_card_from_access_review.py --help
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/build_scene_card_from_access_review.py scripts/run_regression_checks.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

Claim status after Loop 1T:

- Local tooling: Level 1, scene-card generator regression-tested.
- Public-data approval: not achieved.
- Real-scene ingestion/calibration: not achieved.
