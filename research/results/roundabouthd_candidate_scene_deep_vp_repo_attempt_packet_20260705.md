# External Repo Attempt Packet

Date: 2026-07-05
Packet status: template_ready
Method ID: deep_vp
Scene ID: roundabouthd_candidate_scene
Claim level: 0
Baseline config version: 2026-07-05
Install status: not_started

## Claim Policy

- Before completion: attempt packet template only; no local execution is proven by this packet before artifacts exist
- Completion ceiling: locally attempted external baseline; reproduction, superiority, and calibration-quality claims require comparison evidence
- Claim boundary: Traffic-specific vanishing-point evidence only; full calibration claims require a successful preview or evaluation artifact plus comparison to local geometry.

## Readiness Source

- Readiness JSON: research/results/first_wave_baseline_readiness_20260705.json
- Readiness SHA256: 445849fd0bcad2bc806c77fd732b9fdf74ca721d9a5b2d10eb31e204bcab59db
- Method packet status: ready_for_scene_specific_planning
- Method execution status: blocked_until_scene_and_install
- Repo URL: https://github.com/kocurvik/deep_vp
- Paper URL: https://arxiv.org/abs/2103.11438

## Artifact Paths

| Artifact | Path | Exists |
|---|---|---|
| scene_intake_bundle | research/results/roundabouthd_candidate_scene_intake_bundle.json | False |
| scene_card | data/scenes/roundabouthd_candidate_scene.json | False |
| frame_manifest | data/frames/roundabouthd_candidate_scene/manifest.json | False |
| run_plan_json | research/results/roundabouthd_candidate_scene_deep_vp_run_plan.json | False |
| result_json | outputs/deep_vp/roundabouthd_candidate_scene/deep_vp_preview_results.json | False |
| frame_list | outputs/deep_vp/roundabouthd_candidate_scene/frame_list.txt | False |
| run_manifest | research/run_manifests/roundabouthd_candidate_scene_deep_vp_external_attempt_manifest.json | False |
| attempt_note | research/results/roundabouthd_candidate_scene_deep_vp_attempt_20260705.md | False |

## Minimum Output Requirements

- output JSON from scripts/run_external_baseline.py or method-specific preview command
- pretrained model source and hash
- input frame folder or video path
- vanishing point or heatmap artifact
- focal length and road-plane orientation output if produced
- stdout/stderr or failure note if preview script fails
- frame list and frame hashes
- validated repo attempt note with --require-output

## Required Record Fields

- repo commit hash: pending_completed_attempt (pending_completed_attempt)
- Python version and package versions: pending_completed_attempt (pending_completed_attempt)
- pretrained model source and hash: pending_completed_attempt (pending_completed_attempt)
- input video or frame folder: pending_completed_attempt (pending_completed_attempt)
- vanishing point or heatmap output: pending_completed_attempt (pending_completed_attempt)
- focal length and road-plane orientation output if produced: pending_completed_attempt (pending_completed_attempt)

## Minimum Requirement Status

- output JSON from scripts/run_external_baseline.py or method-specific preview command: pending_completed_attempt
- pretrained model source and hash: pending_completed_attempt
- input frame folder or video path: pending_completed_attempt
- vanishing point or heatmap artifact: pending_completed_attempt
- focal length and road-plane orientation output if produced: pending_completed_attempt
- stdout/stderr or failure note if preview script fails: pending_completed_attempt
- frame list and frame hashes: pending_completed_attempt
- validated repo attempt note with --require-output: pending_completed_attempt

## Completion Checklist

- readiness_packet: method packet exists in first-wave readiness JSON [satisfied]
- scene_intake: research/results/roundabouthd_candidate_scene_intake_bundle.json [pending_until_file_exists]
- scene_card: data/scenes/roundabouthd_candidate_scene.json [pending_until_file_exists]
- frame_manifest: data/frames/roundabouthd_candidate_scene/manifest.json [pending_until_file_exists]
- run_plan: research/results/roundabouthd_candidate_scene_deep_vp_run_plan.json [pending_until_file_exists]
- method_output: outputs/deep_vp/roundabouthd_candidate_scene/deep_vp_preview_results.json [pending_until_file_exists]
- frame_list: outputs/deep_vp/roundabouthd_candidate_scene/frame_list.txt [pending_until_file_exists]
- run_manifest: research/run_manifests/roundabouthd_candidate_scene_deep_vp_external_attempt_manifest.json [pending_until_file_exists]
- repo_attempt_note: research/results/roundabouthd_candidate_scene_deep_vp_attempt_20260705.md [pending_until_validated_with_require_output]
- method_minimum_output: output JSON from scripts/run_external_baseline.py or method-specific preview command [pending_completed_attempt]
- method_minimum_output: pretrained model source and hash [pending_completed_attempt]
- method_minimum_output: input frame folder or video path [pending_completed_attempt]
- method_minimum_output: vanishing point or heatmap artifact [pending_completed_attempt]
- method_minimum_output: focal length and road-plane orientation output if produced [pending_completed_attempt]
- method_minimum_output: stdout/stderr or failure note if preview script fails [pending_completed_attempt]
- method_minimum_output: frame list and frame hashes [pending_completed_attempt]
- method_minimum_output: validated repo attempt note with --require-output [pending_completed_attempt]

## Validation Commands

```bash
python3 scripts/validate_repo_attempt_note.py --note research/results/roundabouthd_candidate_scene_deep_vp_attempt_20260705.md
python3 scripts/validate_repo_attempt_note.py --note research/results/roundabouthd_candidate_scene_deep_vp_attempt_20260705.md --require-output
python3 scripts/validate_repo_attempt_packet.py --packet research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json
python3 scripts/validate_repo_attempt_packet.py --packet research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json --require-complete
```
