# External Repo Attempt Packet

Date: 2026-07-05
Packet status: template_ready
Method ID: geocalib
Scene ID: roundabouthd_candidate_scene
Claim level: 0
Baseline config version: 2026-07-05
Install status: not_started

## Claim Policy

- Before completion: attempt packet template only; no local execution is proven by this packet before artifacts exist
- Completion ceiling: locally attempted external baseline; reproduction, superiority, and calibration-quality claims require comparison evidence
- Claim boundary: Intrinsics and gravity evidence only unless paired with road-plane homography, pose, or map evidence.

## Readiness Source

- Readiness JSON: research/results/first_wave_baseline_readiness_20260705.json
- Readiness SHA256: 445849fd0bcad2bc806c77fd732b9fdf74ca721d9a5b2d10eb31e204bcab59db
- Method packet status: ready_for_scene_specific_planning
- Method execution status: blocked_until_scene_and_install
- Repo URL: https://github.com/cvg/GeoCalib
- Paper URL: https://arxiv.org/abs/2409.06704

## Artifact Paths

| Artifact | Path | Exists |
|---|---|---|
| scene_intake_bundle | research/results/roundabouthd_candidate_scene_intake_bundle.json | False |
| scene_card | data/scenes/roundabouthd_candidate_scene.json | False |
| frame_manifest | data/frames/roundabouthd_candidate_scene/manifest.json | False |
| run_plan_json | research/results/roundabouthd_candidate_scene_geocalib_run_plan.json | False |
| result_json | outputs/geocalib/roundabouthd_candidate_scene/geocalib_results.json | False |
| frame_list | outputs/geocalib/roundabouthd_candidate_scene/frame_list.txt | False |
| run_manifest | research/run_manifests/roundabouthd_candidate_scene_geocalib_external_attempt_manifest.json | False |
| attempt_note | research/results/roundabouthd_candidate_scene_geocalib_attempt_20260705.md | False |

## Minimum Output Requirements

- output JSON from scripts/run_external_baseline.py
- camera model used for inference
- intrinsics or focal/FoV representation
- gravity, horizon, or up-vector output when available
- confidence or uncertainty output when available
- frame list and frame hashes
- repo commit hash and checkpoint/model hash
- validated repo attempt note with --require-output

## Required Record Fields

- repo commit hash: pending_completed_attempt (pending_completed_attempt)
- Python and PyTorch versions: pending_completed_attempt (pending_completed_attempt)
- checkpoint/model source and hash: pending_completed_attempt (pending_completed_attempt)
- camera model: pending_completed_attempt (pending_completed_attempt)
- shared intrinsics setting: pending_completed_attempt (pending_completed_attempt)
- intrinsics: pending_completed_attempt (pending_completed_attempt)
- gravity or horizon output: pending_completed_attempt (pending_completed_attempt)
- confidence or uncertainty output when available: pending_completed_attempt (pending_completed_attempt)

## Minimum Requirement Status

- output JSON from scripts/run_external_baseline.py: pending_completed_attempt
- camera model used for inference: pending_completed_attempt
- intrinsics or focal/FoV representation: pending_completed_attempt
- gravity, horizon, or up-vector output when available: pending_completed_attempt
- confidence or uncertainty output when available: pending_completed_attempt
- frame list and frame hashes: pending_completed_attempt
- repo commit hash and checkpoint/model hash: pending_completed_attempt
- validated repo attempt note with --require-output: pending_completed_attempt

## Completion Checklist

- readiness_packet: method packet exists in first-wave readiness JSON [satisfied]
- scene_intake: research/results/roundabouthd_candidate_scene_intake_bundle.json [pending_until_file_exists]
- scene_card: data/scenes/roundabouthd_candidate_scene.json [pending_until_file_exists]
- frame_manifest: data/frames/roundabouthd_candidate_scene/manifest.json [pending_until_file_exists]
- run_plan: research/results/roundabouthd_candidate_scene_geocalib_run_plan.json [pending_until_file_exists]
- method_output: outputs/geocalib/roundabouthd_candidate_scene/geocalib_results.json [pending_until_file_exists]
- frame_list: outputs/geocalib/roundabouthd_candidate_scene/frame_list.txt [pending_until_file_exists]
- run_manifest: research/run_manifests/roundabouthd_candidate_scene_geocalib_external_attempt_manifest.json [pending_until_file_exists]
- repo_attempt_note: research/results/roundabouthd_candidate_scene_geocalib_attempt_20260705.md [pending_until_validated_with_require_output]
- method_minimum_output: output JSON from scripts/run_external_baseline.py [pending_completed_attempt]
- method_minimum_output: camera model used for inference [pending_completed_attempt]
- method_minimum_output: intrinsics or focal/FoV representation [pending_completed_attempt]
- method_minimum_output: gravity, horizon, or up-vector output when available [pending_completed_attempt]
- method_minimum_output: confidence or uncertainty output when available [pending_completed_attempt]
- method_minimum_output: frame list and frame hashes [pending_completed_attempt]
- method_minimum_output: repo commit hash and checkpoint/model hash [pending_completed_attempt]
- method_minimum_output: validated repo attempt note with --require-output [pending_completed_attempt]

## Validation Commands

```bash
python3 scripts/validate_repo_attempt_note.py --note research/results/roundabouthd_candidate_scene_geocalib_attempt_20260705.md
python3 scripts/validate_repo_attempt_note.py --note research/results/roundabouthd_candidate_scene_geocalib_attempt_20260705.md --require-output
python3 scripts/validate_repo_attempt_packet.py --packet research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json
python3 scripts/validate_repo_attempt_packet.py --packet research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json --require-complete
```
