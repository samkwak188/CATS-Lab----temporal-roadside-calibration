# Access Approval Request Contract

Date: 2026-07-05  
Purpose: Convert a conditional access review into concrete mentor/data-steward decisions before public data ingestion.

## Scope

The access review records evidence and current status. The approval request packet extracts the unresolved decisions and presents them in a yes/no/conditional form.

Use this contract when:

- a public candidate is selected but conditional
- access, license scope, privacy, screenshot sharing, redistribution, storage, or retention is unresolved
- a mentor or data steward must decide whether the dataset can move into scene-card registration

## Generator

```bash
python3 scripts/build_access_approval_request.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --candidate-scores research/results/public_sample_intake_scores_<YYYYMMDD>.json \
  --output-json research/results/<candidate>_approval_request_<YYYYMMDD>.json \
  --output-md research/results/<candidate>_approval_request_<YYYYMMDD>.md
```

## Required Decisions

The generated packet asks for decisions on:

- download approval
- scene-card registration approval
- frame extraction approval
- screenshot, overlay, BEV, and visual-report sharing
- raw and derived data redistribution
- license scope across videos, labels, code, and derived outputs
- privacy constraints for public-road imagery
- storage path, retention, and deletion plan
- required citation wording

## Status Values

| Status | Meaning |
|---|---|
| `needs_decision` | Access review is conditional or incomplete; no data ingestion is allowed. |
| `approved_for_ingestion` | Access review already states approval for download, scene card, and frame extraction. |
| `rejected` | Source should not be used. |

## Current RoundaboutHD Packet

Generated packet: `research/results/roundabouthd_approval_request_20260705.md`

Current status: `needs_decision`

The packet is ready to send to a mentor or data steward. It does not itself approve data use. Approval must be recorded back into `research/results/roundabouthd_access_review_20260705.md`, after which:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/roundabouthd_access_review_20260705.md \
  --require-approved
```

must pass before download, scene-card registration, frame extraction, or derived visual display.
