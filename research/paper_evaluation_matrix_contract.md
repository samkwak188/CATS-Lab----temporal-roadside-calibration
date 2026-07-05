# Paper Evaluation Matrix Contract

Date: 2026-07-05
Purpose: Define the paper-facing reporting gate that maps each claim level to required tables, plots, artifacts, metrics, validators, allowed wording, and blocked wording.

## Scope

The paper evaluation matrix is a reporting-control artifact. It does not create calibration evidence, run a method, or approve a dataset. It translates the existing evidence ladder into a concrete paper assembly checklist so a draft cannot silently claim beyond the workspace evidence.

The current workspace ceiling is Level 1:

```text
Source-backed planning and local tooling/synthetic-fixture readiness only.
```

Empirical real-scene claims are not allowed until a strict scene card, frame manifest, real annotations/results, visual review, and the relevant higher-level gates exist.

## Build Command

```bash
python3 scripts/build_paper_evaluation_matrix.py \
  --source-index research/results/external_source_index_<YYYYMMDD>.json \
  --readiness-report research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --comparison-readiness research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --claim-rubric research/claim_evidence_rubric.md \
  --benchmark-protocol research/benchmark_protocol.md \
  --method-matrix research/method_matrix.md \
  --evidence-ledger research/evidence_ledger.md \
  --output-json research/results/paper_evaluation_matrix_<YYYYMMDD>.json \
  --output-md research/results/paper_evaluation_matrix_<YYYYMMDD>.md \
  --date <YYYY-MM-DD>
```

## Required Matrix Fields

| Field | Purpose |
|---|---|
| `matrix_type` | must be `paper_evaluation_matrix` |
| `maximum_reportable_claim_level` | current claim ceiling from source, fixture, and comparison gates |
| `empirical_real_scene_claims_allowed` | false until real scene gates pass |
| `current_workspace_status` | source index, first-wave readiness, and comparison readiness summary |
| `claim_level_rows` | exactly Levels 0 through 8 |
| `paper_assembly_order` | order for report sections |
| `validation_commands` | commands required before paper-facing use |
| `files` | hashed source inputs where available |
| `provenance` | generation timestamp, script hash, input records, and declared outputs |

## Required Row Fields

Each claim-level row must include:

- claim level and claim name
- paper section
- allowed wording
- required artifacts
- required tables
- required figures or plots
- required metrics
- validators or gates
- primary source anchors
- forbidden wording
- current status
- blocked reason when blocked

## Validation Commands

Structural and wording validation:

```bash
python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_<YYYYMMDD>.json
```

Current-workspace consistency validation:

```bash
python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_<YYYYMMDD>.json \
  --require-current-consistency
```

The consistency gate currently requires:

- maximum reportable claim level is 1
- empirical real-scene claims are false
- Levels 0 and 1 are ready
- Levels 2 through 8 are blocked
- comparison readiness is not `ready_for_method_comparison`

## Claim Boundary

Passing this gate allows the team to write a paper plan, table list, figure list, and claim checklist that reflects the current evidence. It does not allow:

- real-scene calibration claims
- method ranking
- metric speed or traffic analytics
- research contribution claims
- AV-like behavior inference

Those require the higher gates in `research/claim_evidence_rubric.md`.
