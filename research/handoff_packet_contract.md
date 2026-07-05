# Scene Handoff Packet Contract

Date: 2026-07-05  
Purpose: Bundle scene evidence, claim ceiling, hashes, and next actions for mentor-facing review.

## Why This Exists

By the time a scene reaches review, evidence is spread across scene cards, frame manifests, readiness reports, visual reviews, calibration outputs, repo attempt notes, result summaries, and run manifests. The handoff packet is a generated index that makes the evidence inspectable in one place.

`scripts/build_handoff_packet.py` does not replace validators. It records what exists, what is missing, what is hashed, and what claim level is currently supported by the readiness report.

## Required Command

```bash
python3 scripts/build_handoff_packet.py \
  --scene-id <scene> \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --readiness-report research/results/<scene>_readiness_report.json \
  --visual-review research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --homography-results outputs/homography/<scene>_reference.json \
  --stability-result outputs/homography/<scene>_stability.json \
  --trajectory-sensitivity outputs/trajectory_sensitivity/<scene>_sensitivity.json \
  --comparison-readiness research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --result-summary research/results/calibration_output_summary.md \
  --run-manifests research/run_manifests/<scene>_*.json \
  --output-json research/results/<scene>_handoff_packet.json \
  --output-md research/results/<scene>_handoff_packet.md
```

Only include arguments for artifacts that exist. Missing core artifacts are reported in the packet.

## Packet Contents

The packet records:

- scene ID
- packet status
- claim ceiling from the readiness report
- visual-review decision when available
- artifact index grouped by evidence type
- file existence, size, and SHA256 for local files
- missing core artifacts
- recommended next actions
- embedded provenance for the packet itself
- comparison-readiness report when learned-baseline comparisons are being reviewed

## Packet Status

| Status | Meaning |
|---|---|
| `ready_for_review` | scene card, frame manifest, and parseable readiness report are present |
| `partial_no_readiness_report` | scene and frame evidence may exist, but the claim ceiling cannot be imported |
| `missing_core_artifacts` | one or more required core artifacts are absent |

## Claim Rules

- The handoff packet does not create new evidence.
- The claim ceiling is imported from the readiness report.
- A visual-review decision can block or support a claim, but cannot raise the claim level beyond numeric evidence.
- Missing run manifests, repo notes, or visual reviews remain blockers for their corresponding claim lanes.
- Missing comparison-readiness reports remain blockers for learned-baseline comparison claims.

Use the packet as the mentor-facing table of contents for review, not as a substitute for artifact-level validation.
