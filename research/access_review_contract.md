# Public Data Access Review Contract

Date: 2026-07-05  
Purpose: Require an auditable access, license, privacy, and storage review before any public traffic dataset is downloaded, registered as a scene, or shown in derived outputs.

## Scope

This contract sits before the scene-card gate. A scene card describes data that is already approved for local use. An access-review note decides whether a public source is allowed to move into scene-card registration.

Use this contract for:

- public traffic video datasets
- public archive downloads
- challenge data
- public samples discovered through GitHub, Hugging Face, institutional archives, or paper pages

Do not use this contract as a substitute for legal advice. It is a research-governance checkpoint that records what was checked and what remains blocked.

## Required Validator

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md
```

To approve ingestion, the stricter gate must pass:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --require-approved
```

`--require-approved` requires:

- decision is `approve`
- download is allowed
- scene-card registration is allowed
- frame extraction is allowed

## Required Fields

Top-level fields:

```text
Date
Reviewer role
Candidate ID
Candidate name
Primary source URL
Access URL
Dataset DOI
Claim level
Claim wording
Forbidden wording
```

Required sections:

```text
Source Evidence
License and Access
Privacy and Storage
Ingestion Readiness
Decision
```

## Decision Semantics

| Decision | Meaning | Data Ingestion Allowed |
|---|---|---:|
| `approve` | Access, license, privacy, storage, citation, and redistribution/display limits are sufficiently resolved for local use. | yes, if `--require-approved` passes |
| `conditional` | Source is useful and documented, but one or more blockers remain. | no |
| `reject` | Source should not be used for the current project. | no |

## RoundaboutHD Current Status

Current review: `research/results/roundabouthd_access_review_20260705.md`

Decision: `conditional`

Reason:

- RoundaboutHD is a strong first public fallback after Loop 1P.
- Official sources establish public archive access, 8GB dataset size, camera-modeling/geometry files, tracking annotations, and a dataset DOI.
- The Bath archive record labels the data file entry as `Software: MIT License`, but video redistribution, screenshot sharing, derived outputs, and privacy handling still need human review before ingestion.

Therefore, RoundaboutHD is not approved for download, scene-card registration, frame extraction, or public display in the current workspace state.

## Required Next Evidence For Approval

Before changing the RoundaboutHD review to `approve`, record:

- completed approval request decisions from `research/results/roundabouthd_approval_request_20260705.md`
- mentor or data-steward approval
- storage path outside git
- citation requirement
- license interpretation for the video data, not only code/evaluation scripts
- whether derived frames, BEV images, overlays, and screenshots may be shared
- privacy handling for public-road imagery
- retention or deletion plan

After approval, the next artifact is a strict scene card under `data/scenes/`, followed by frame extraction and a scene readiness report.
