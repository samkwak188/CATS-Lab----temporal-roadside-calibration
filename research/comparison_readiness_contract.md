# Comparison Readiness Contract

Date: 2026-07-05
Purpose: Define the evidence gate required before local controls and first-wave external baseline outputs may be compared.

## Scope

This gate applies before comparing GeoCalib, AnyCalib, deep_vp, or any future external calibration output against local roadside-camera controls.

The gate does not run a method and does not create calibration evidence. It checks whether the existing scene, local geometry, visual review, stability, downstream sensitivity, completed repo-attempt packets, and summary artifacts are complete enough to support a Level 5 learned-baseline comparison claim.

## Build Command

```bash
python3 scripts/build_comparison_readiness_report.py \
  --scene-id <scene> \
  --scene-intake-bundle research/results/<scene>_intake_bundle.json \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --readiness-report research/results/<scene>_readiness_report.json \
  --handoff-packet research/results/<scene>_handoff_packet.json \
  --visual-review research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --homography-points data/annotations/<scene>.json \
  --homography-results outputs/homography/<scene>_reference.json \
  --stability-result outputs/homography/<scene>_stability.json \
  --trajectory-sensitivity outputs/trajectory_sensitivity/<scene>_sensitivity.json \
  --result-summary research/results/<scene>_comparison_summary.md \
  --repo-attempt-packets research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-json research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --output-md research/results/<scene>_comparison_readiness_<YYYYMMDD>.md
```

Only include external repo-attempt packets for methods being compared. The report requires every listed packet to be completed and to use the same frame manifest as the comparison report.

## Required Gates

| Gate | Required Evidence |
|---|---|
| `scene_evidence` | scene-intake bundle, scene card, frame manifest, scene readiness report, handoff packet |
| `local_geometry_control` | validated homography annotations and at least one homography result with provenance |
| `visual_review` | visual-review note that can pass `scripts/validate_visual_review_note.py --require-artifacts` |
| `temporal_stability` | stability JSON with reference comparison, consecutive drift, and provenance |
| `downstream_sensitivity` | trajectory sensitivity JSON with homography analyses, sensitivity comparison, and provenance |
| `external_attempt_packets` | completed repo-attempt packet for each selected external method |
| `comparison_summary` | Markdown or report artifact summarizing the comparison decision |

## Validation Commands

Structural validation:

```bash
python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/<scene>_comparison_readiness_<YYYYMMDD>.json
```

Hard comparison gate:

```bash
python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --require-comparison
```

The hard gate runs the completed repo-attempt packet validator and the visual-review validator. It also requires all report gates to be ready, claim level to be at least 5, and required artifacts to exist.

## Claim Boundary

If `--require-comparison` passes, the project may say that selected external outputs are ready for fair comparison against local controls on the same scene.

It still must not claim:

- full reproduction quality
- method superiority
- metric traffic analytics
- AV-like behavior inference

Those claims require the higher levels in `research/claim_evidence_rubric.md`.

