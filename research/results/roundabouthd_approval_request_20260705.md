# Access Approval Request: RoundaboutHD

Date: 2026-07-05
Status: needs_decision
Access review: research/results/roundabouthd_access_review_20260705.md

## Source Snapshot

- Candidate ID: roundabouthd
- Primary source: https://github.com/siri-rouser/RoundaboutHD
- Access URL: https://researchdata.bath.ac.uk/1574/
- Dataset DOI: https://doi.org/10.15125/BATH-01574
- Dataset version: 1
- Dataset size: 8GB archive record
- License label: Software: MIT License on the Bath archive data file entry
- Current access decision: conditional

## Blocking Issues

- license scope
- redistribution
- screenshot sharing
- privacy review
- storage path

## Required Decisions

| ID | Question | Current Status | Requested Answer |
|---|---|---|---|
| download | May this dataset be downloaded to the approved local storage path? | no | yes / no / yes_with_conditions |
| scene_card | May a strict scene card be created for a selected clip or subset? | no | yes / no / yes_with_conditions |
| frame_extraction | May frames be extracted for local calibration experiments? | no | yes / no / yes_with_conditions |
| screenshots_and_overlays | May screenshots, overlays, BEV views, or annotated images be shown in mentor/professional materials? | not_approved | yes / no / yes_with_conditions |
| redistribution | May raw videos, extracted frames, labels, or derived files be redistributed outside the local workspace? | not_approved | yes / no / yes_with_conditions |
| license_scope | Does the recorded license permission apply to video data, labels, evaluation code, and derived outputs? | needs_human_review_before_treating_video_redistribution_as_approved | yes / no / yes_with_conditions |
| privacy | Are privacy controls sufficient for public-road imagery in the intended use? | pending | yes / no / yes_with_conditions |
| storage_and_retention | What storage path, retention period, and deletion plan are approved? | not_available | yes / no / yes_with_conditions |
| citation | What citation text is required in reports, slides, papers, and manifests? | Lin, Lockyer, Starwit Technologies GmbH, 2025, Dataset for RoundaboutHD, University of Bath Research Data Archive | yes / no / yes_with_conditions |

## Next Actions

- Send this approval request to mentor/data steward.
- Record yes/no/conditional decisions in the access review.
- Do not download, register, extract frames, or display derived imagery until --require-approved passes.

## Guardrail

Do not download, register a scene card, extract frames, run calibration, or publish derived imagery until the access review passes `scripts/validate_access_review_note.py --require-approved`.
