# Loop 1Z: Paper Evaluation Matrix

Date: 2026-07-05

## Purpose

Loop 1Z converts the claim-evidence ladder into a paper-facing evaluation matrix. The goal is to make the future report precise before any empirical claims are written: every claim level must name its required artifacts, tables, plots, metrics, validators, source anchors, allowed wording, and forbidden wording.

This loop is intentionally bounded. It finishes the non-data reporting gate and does not start another research cycle.

## Inputs

| Input | Role |
|---|---|
| `research/results/external_source_index_20260705.json` | source-index status and first-wave source decisions |
| `research/results/first_wave_baseline_readiness_20260705.json` | method readiness packets for GeoCalib, AnyCalib, and deep_vp |
| `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json` | current Level 5 comparison gate status |
| `research/claim_evidence_rubric.md` | authoritative claim ladder |
| `research/benchmark_protocol.md` | experiment track and reporting protocol |
| `research/method_matrix.md` | baseline order and method-precondition decisions |
| `research/evidence_ledger.md` | loop evidence history and open verification tasks |

## Outputs

| Output | Status |
|---|---|
| `scripts/build_paper_evaluation_matrix.py` | implemented |
| `scripts/validate_paper_evaluation_matrix.py` | implemented |
| `research/paper_evaluation_matrix_contract.md` | implemented |
| `research/results/paper_evaluation_matrix_20260705.json` | generated |
| `research/results/paper_evaluation_matrix_20260705.md` | generated |
| `research/run_manifests/loop_1z_paper_evaluation_matrix_manifest.json` | recorded after final verification |

## Current Matrix Result

| Item | Value |
|---|---|
| matrix status | `ready_for_planning` |
| maximum reportable claim level | `1` |
| maximum reportable wording | source-backed planning and local tooling/synthetic-fixture readiness only |
| empirical real-scene claims allowed | `false` |
| ready levels | 0, 1 |
| blocked levels | 2, 3, 4, 5, 6, 7, 8 |

Level 0 is ready because source/index evidence is organized. Level 1 is ready because local scripts, synthetic/template fixtures, regression checks, compile checks, provenance, and manifests exist. Levels 2 through 8 remain blocked because no approved real scene, strict scene card, frame manifest, real annotations, visual review, temporal real outputs, completed external repo outputs, comparison-ready report, metric tracks, labels, or simulation evidence exists.

## Validation

Required checks:

```bash
python3 scripts/build_paper_evaluation_matrix.py --help
python3 scripts/validate_paper_evaluation_matrix.py --help
python3 scripts/build_paper_evaluation_matrix.py \
  --output-json research/results/paper_evaluation_matrix_20260705.json \
  --output-md research/results/paper_evaluation_matrix_20260705.md \
  --date 2026-07-05
python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_20260705.json
python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_20260705.json \
  --require-current-consistency
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/build_paper_evaluation_matrix.py scripts/validate_paper_evaluation_matrix.py scripts/run_regression_checks.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

## Professional Use

Use `research/results/paper_evaluation_matrix_20260705.md` as the current paper-assembly checklist. A paper draft may include source rationale, tooling readiness, synthetic-fixture limitations, and a future empirical plan. It must not include real-scene calibration, method superiority, metric traffic analytics, research contribution, or AV-like behavior claims until the corresponding gates are satisfied.
