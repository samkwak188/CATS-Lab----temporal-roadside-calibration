# Output Provenance Contract

Date: 2026-07-04  
Purpose: Define the minimum provenance expected in generated calibration artifacts.

## Required Fields for JSON Outputs

Every generated calibration JSON or frame-extraction manifest JSON should include:

| Field | Meaning |
|---|---|
| `provenance.created_utc` | generation timestamp in UTC |
| `provenance.cwd` | working directory for the command |
| `provenance.argv` | exact command arguments seen by the script |
| `provenance.script.path` | script that wrote the artifact |
| `provenance.script.sha256` | script hash at generation time |
| `provenance.environment.python_version` | Python runtime |
| `provenance.environment.platform` | OS/platform |
| `provenance.environment.machine` | CPU architecture |
| `provenance.environment.packages` | relevant package versions |
| `provenance.inputs` | input file existence, size, and SHA256 where available |
| `provenance.declared_outputs` | output paths requested by the command |
| `frame_files` | extracted-frame existence, size, and SHA256 records for frame manifests |

## Current Coverage

| Script | Provenance Coverage |
|---|---|
| `scripts/compute_homography.py` | JSON output includes provenance |
| `scripts/score_homography_stability.py` | JSON output includes provenance |
| `scripts/perturb_homography.py` | JSON output includes provenance |
| `scripts/analyze_trajectory_sensitivity.py` | JSON output includes provenance |
| `scripts/extract_frames.py` | `data/frames/<scene>/manifest.json` includes extraction parameters, source video metadata, frame records, frame hashes, and embedded provenance |
| `scripts/build_external_source_index.py` | source-index JSON includes provenance, registry hash, validation status, decision groups, and claim policy |
| `scripts/build_first_wave_readiness_packets.py` | readiness-packet JSON includes provenance, source-index hash, baseline-config hash, method blockers, output requirements, and claim policy |
| `scripts/build_repo_attempt_packet.py` | repo-attempt packet JSON includes provenance, readiness hash, scene/run/output artifact records, method record fields, output requirement status, and claim policy |
| `scripts/validate_repo_attempt_packet.py` | validation gate for readiness-bound repo-attempt packets; completed packets should be hashed in loop manifests |
| `scripts/build_comparison_readiness_report.py` | comparison-readiness JSON includes provenance, scene/local/external artifact records, same-frame packet checks, gate statuses, and claim policy |
| `scripts/validate_comparison_readiness_report.py` | validation gate for Level 5 comparison readiness; requires completed repo-attempt packets and visual-review validation in hard-gate mode |
| `scripts/build_paper_evaluation_matrix.py` | paper evaluation matrix JSON includes provenance, source/readiness/comparison status, claim-level rows, required tables/plots/metrics, and validation commands |
| `scripts/validate_paper_evaluation_matrix.py` | validation gate for paper-facing claim wording, complete Level 0-8 rows, and current workspace consistency |
| `scripts/plan_external_baseline_run.py` | run-plan JSON includes provenance and writes a frame-list handoff |
| `scripts/plan_post_approval_scene_workflow.py` | workflow-plan JSON includes provenance, preflight results, command sequence, and blocked/ready status |
| `scripts/run_external_baseline.py` | dry-run and successful external baseline JSON outputs include provenance |
| `scripts/build_scene_readiness_report.py` | readiness JSON includes provenance and hashes declared inputs |
| `scripts/build_handoff_packet.py` | handoff packet JSON includes provenance and file records for included artifacts |
| `scripts/summarize_calibration_outputs.py` | Markdown summary includes provenance section |
| `scripts/record_run_manifest.py` | separate command-level manifest with input/output hashes |
| `scripts/validate_scene_card.py` | validation gate for scene metadata; scene cards should be hashed in loop manifests |
| `scripts/validate_visual_review_note.py` | validation gate for visual-review notes; notes should be hashed in loop manifests |

## Interpretation

Embedded provenance helps audit individual outputs. Run manifests help audit a multi-command loop. Professional claims should have both:

```text
artifact provenance + loop run manifest + result summary table
```

Dataset scene cards are assertions about source, access, privacy, and available ground truth. They are not generated measurement outputs, so they should be validated in strict mode and then included as hashed inputs in loop run manifests.

## Known Limits

- A JSON file cannot include a stable hash of itself at creation time without a two-pass signing process.
- Existing template outputs are still synthetic and do not prove real-world calibration.
- External repo attempts must still record repo commit hashes and checkpoint hashes separately.
- First-wave external repo attempts must bind their Markdown note, output JSON, run manifest, frame list, scene artifacts, install approval, and method-specific record fields in a repo-attempt packet.
- Learned-baseline comparisons must bind scene artifacts, local geometry controls, visual review, stability, downstream sensitivity, completed repo-attempt packets, and comparison summary in a comparison-readiness report.
- Paper-facing drafts must bind the claim ladder, source index, first-wave readiness, comparison readiness, and current claim ceiling in a paper evaluation matrix before making report-level claims.
- Scene-card fields must still be checked against access receipts and license text; strict validation enforces structure, local storage existence, and source-file SHA256 when applicable.
- External baseline run plans and dry-run outputs are pre-execution evidence only; they do not prove calibration performance.
