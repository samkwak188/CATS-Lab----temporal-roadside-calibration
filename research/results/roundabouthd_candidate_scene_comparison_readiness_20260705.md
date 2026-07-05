# Comparison Readiness Report

Date: 2026-07-05
Scene ID: roundabouthd_candidate_scene
Comparison status: blocked_missing_scene_evidence
Claim level: 0

## Claim Policy

- Allowed wording: Comparison-readiness planning or blocked-gate evidence only.
- Forbidden wording: Do not compare, rank, or describe external outputs as mentor-ready while any comparison gate is blocked.
- Ready external methods: none

## Gates

| Gate | Status | Summary |
|---|---|---|
| scene_evidence | blocked | Scene evidence is incomplete. |
| local_geometry_control | blocked | Validated homography annotations and a local homography control are required before external output comparison. |
| visual_review | blocked | Visual review note is missing. |
| temporal_stability | blocked | Temporal stability evidence is missing or incomplete. |
| downstream_sensitivity | blocked | Downstream trajectory sensitivity evidence is missing or incomplete. |
| external_attempt_packets | blocked | One or more external attempt packets are missing or incomplete. |
| comparison_summary | blocked | Comparison summary is missing. |

## scene_evidence

Missing:
- scene intake bundle
- scene card
- frame manifest
- scene readiness report
- handoff packet
Errors:
- scene intake bundle: path does not exist
- scene card: path does not exist
- frame manifest: path does not exist
- scene readiness report: path does not exist
- handoff packet: path does not exist

## local_geometry_control

Missing:
- homography annotations
Errors:
- homography annotations: path does not exist
- homography result: path not provided

## visual_review

Missing:
- visual review

## temporal_stability

Missing:
- temporal stability result
Errors:
- temporal stability result: path does not exist

## downstream_sensitivity

Missing:
- trajectory sensitivity result
Errors:
- trajectory sensitivity result: path does not exist

## external_attempt_packets

Errors:
- repo attempt packet: packet is not ready_for_completed_validation
- repo attempt packet: packet is not ready_for_completed_validation
- repo attempt packet: packet is not ready_for_completed_validation

## comparison_summary

Missing:
- comparison summary

## Validation Commands

```bash
python3 scripts/validate_comparison_readiness_report.py --report research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json
python3 scripts/validate_comparison_readiness_report.py --report research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json --require-comparison
```
