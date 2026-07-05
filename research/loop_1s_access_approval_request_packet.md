# Loop 1S: Access Approval Request Packet

Date: 2026-07-05  
Status: implemented, regression-tested, no data approved or downloaded

## Objective

Loop 1S prepares the exact mentor/data-steward approval packet needed to move RoundaboutHD from conditional access review to possible scene ingestion. The packet turns the remaining blockers into explicit decisions rather than leaving them as narrative warnings.

## Source Refresh

Primary sources checked on 2026-07-05:

| Source | Evidence Used |
|---|---|
| https://github.com/siri-rouser/RoundaboutHD | public repository, access links, dataset structure, geo-mapping files, videos, tracking/evaluation formats |
| https://researchdata.bath.ac.uk/1574/ | Bath archive record, DOI, 8GB archive file, version 1, citation, collection and technical notes |
| https://arxiv.org/abs/2507.08729 | paper description of 40 minutes of four-camera 4K/15 FPS labeled video, 512 vehicle identities, camera modelling/geometry information |
| https://researchdata.bath.ac.uk/protocols/licences/ | Bath license protocol and reuse context |

## Implemented Artifacts

- `scripts/build_access_approval_request.py`
- `research/access_approval_request_contract.md`
- `research/results/roundabouthd_approval_request_20260705.json`
- `research/results/roundabouthd_approval_request_20260705.md`
- regression coverage in `scripts/run_regression_checks.py`

## Generated Decision Packet

RoundaboutHD packet status: `needs_decision`

Blocking issues:

- license scope
- redistribution
- screenshot sharing
- privacy review
- storage path

Required decisions:

| ID | Decision Needed |
|---|---|
| `download` | May the 8GB dataset archive or an approved subset be downloaded to local storage? |
| `scene_card` | May a strict scene card be created for a selected clip or subset? |
| `frame_extraction` | May frames be extracted for calibration experiments? |
| `screenshots_and_overlays` | May screenshots, overlays, BEV views, or annotated images be used in mentor/professional materials? |
| `redistribution` | May raw videos, extracted frames, labels, or derived files leave the local workspace? |
| `license_scope` | Does the license permission apply to video data, labels, evaluation code, and derived outputs? |
| `privacy` | Are privacy controls sufficient for public-road imagery? |
| `storage_and_retention` | What path, retention period, and deletion plan are approved? |
| `citation` | What citation text is required in reports, slides, papers, and manifests? |

## Apply

Use this packet as the approval request before any RoundaboutHD download or scene registration. If a mentor/data steward approves some but not all decisions, record the exact allowed scope in the access review. Do not infer approval from public availability.

## Verify

Verification commands:

```bash
python3 scripts/build_access_approval_request.py --help
python3 scripts/build_access_approval_request.py \
  --access-review research/results/roundabouthd_access_review_20260705.md \
  --candidate-scores research/results/public_sample_intake_scores_20260705.json \
  --output-json research/results/roundabouthd_approval_request_20260705.json \
  --output-md research/results/roundabouthd_approval_request_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/build_access_approval_request.py scripts/run_regression_checks.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

Claim status after Loop 1S:

- Source/access research: Level 0.
- Local tooling: Level 1, approval packet generator regression-tested.
- Public-data approval: not achieved.
- Real-scene ingestion/calibration: not achieved.
