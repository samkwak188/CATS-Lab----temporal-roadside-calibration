# Loop 1Q: Public Access Review Gate

Date: 2026-07-05  
Status: implemented, regression-tested, no dataset downloaded

## Objective

Loop 1P selected RoundaboutHD as the first public fallback if lab footage remains unavailable. Loop 1Q adds the missing governance gate before any public data is downloaded or registered as a scene.

The goal is to prevent a common research failure mode: treating "publicly available" as equivalent to "approved for local processing, screenshots, redistribution, and publication." The access review records the exact source evidence, license label, privacy/storage status, and ingestion decision.

## Source Evidence

Primary sources checked on 2026-07-05:

| Source | Evidence Used |
|---|---|
| https://github.com/siri-rouser/RoundaboutHD | dataset access links; 40 minutes of four-camera 4K 15 FPS footage; dataset structure; geo-mapping camera files; tracking/evaluation format |
| https://researchdata.bath.ac.uk/1574/ | public archive record; 8GB ZIP; dataset DOI; version 1; data collection details; archive license label on the file entry |
| https://arxiv.org/abs/2507.08729 | paper abstract; public data/code claim; camera modelling/geometry information; dataset description |
| https://researchdata.bath.ac.uk/protocols/licences/ | Bath archive license protocol and supported license semantics |

## Implemented Artifacts

- `scripts/validate_access_review_note.py`
- `data/access_reviews/access_review.valid.example.md`
- `data/access_reviews/access_review.invalid.example.md`
- `research/results/roundabouthd_access_review_20260705.md`
- `research/access_review_contract.md`

## Review Result

RoundaboutHD current decision: `conditional`

What is established:

- source is official and public
- archive record exists
- dataset DOI exists
- data size is documented as 8GB
- camera modeling/geometry files are documented in the repository
- tracking and detection annotations are documented

What is not yet approved:

- download into local workspace
- scene-card registration
- frame extraction
- redistribution of raw data
- public display of screenshots, overlays, or BEV visualizations
- interpretation of the archive license label as sufficient for traffic-video reuse

## Gate Behavior

The normal validator confirms that the review note is structurally complete:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/roundabouthd_access_review_20260705.md
```

The approval validator intentionally fails while the decision remains conditional:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/roundabouthd_access_review_20260705.md \
  --require-approved
```

This is expected. The failure prevents RoundaboutHD from moving into Loop 2A until mentor/data-steward approval is recorded.

## Multi-Agent Roles

| Role | Responsibility | Loop 1Q Output |
|---|---|---|
| Literature scout | Verify public source, paper, archive, and license protocol facts. | source evidence in this memo |
| Dataset steward | Write access review and decide whether ingestion is allowed. | `research/results/roundabouthd_access_review_20260705.md` |
| Lead integrator | Add validator, regression coverage, workflow updates, and loop manifest. | scripts, docs, regression, manifest |
| Geometry verifier | Wait until access is approved before any frame-level geometry work. | no geometry action in this loop |

## Future Goal Setup

Future goal: **Loop 2A: First Real Scene Registration and Readiness Packet**

Entry condition:

- lab footage access review is approved, or
- RoundaboutHD access review passes `--require-approved`

Required first action after entry condition:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/roundabouthd_access_review_<YYYYMMDD>.md \
  --require-approved
```

Then create the scene card, validate it with `--require-storage --strict`, extract frames, build the scene readiness report, and generate a mentor handoff packet.

## Verification

Verification commands:

```bash
python3 scripts/validate_access_review_note.py --help
python3 scripts/validate_access_review_note.py \
  --note data/access_reviews/access_review.valid.example.md
python3 scripts/validate_access_review_note.py \
  --note data/access_reviews/access_review.valid.example.md \
  --require-approved
python3 scripts/validate_access_review_note.py \
  --note data/access_reviews/access_review.invalid.example.md
python3 scripts/validate_access_review_note.py \
  --note research/results/roundabouthd_access_review_20260705.md
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/validate_access_review_note.py scripts/run_regression_checks.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

Claim status after Loop 1Q:

- Source/access research: Level 0.
- Local tooling: Level 1.
- Public-data ingestion: not approved.
- Real-scene calibration evidence: not achieved.
