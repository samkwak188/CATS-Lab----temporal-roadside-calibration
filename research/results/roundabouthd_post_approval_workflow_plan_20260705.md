# Post-Approval Scene Workflow Plan: roundabouthd_candidate_scene

Date: 2026-07-05
Workflow status: blocked_access_review
Status reason: The access review does not pass --require-approved.

This planner does not execute ingestion. Run commands in order and stop on the first failure.

## Preflight

- Access review: research/results/roundabouthd_access_review_20260705.md
- Access validator passed: false
- Storage path: data/raw_videos/roundabouthd_candidate_scene.mp4
- Storage exists: false

## Command Sequence

| Step | Enabled | Purpose | Produces |
|---|---:|---|---|
| 01_validate_access_review | true | Confirm the source review is approved for download, scene-card registration, and frame extraction. | none |
| 02_generate_scene_card | false | Generate the canonical scene card and registration plan from the approved access review. | data/scenes/roundabouthd_candidate_scene.json, research/results/roundabouthd_candidate_scene_scene_card_plan.json, research/results/roundabouthd_candidate_scene_scene_card_plan.md |
| 03_validate_scene_card_strict | false | Validate required scene metadata, storage, and checksum before frame extraction. | none |
| 04_extract_frames | false | Extract a bounded, hashable frame set from the approved source video. | data/frames/roundabouthd_candidate_scene/manifest.json, data/frames/roundabouthd_candidate_scene/manifest.csv |
| 05_build_readiness_report | false | Build the scene readiness report and current claim ceiling. | research/results/roundabouthd_candidate_scene_readiness_report.json, research/results/roundabouthd_candidate_scene_readiness_report.md |
| 06_build_handoff_packet | false | Build the mentor-facing artifact index and claim-summary packet. | research/results/roundabouthd_candidate_scene_handoff_packet.json, research/results/roundabouthd_candidate_scene_handoff_packet.md |
| 07_validate_scene_intake_bundle | false | Validate the full approved-access, scene-card, frame, readiness, and handoff bundle. | research/results/roundabouthd_candidate_scene_intake_bundle.json, research/results/roundabouthd_candidate_scene_intake_bundle.md |
| 08_record_execution_manifest | false | Record the completed execution trail after the previous commands pass. | research/run_manifests/roundabouthd_candidate_scene_post_approval_workflow_manifest.json |

## Commands

### 01_validate_access_review

Enabled: true
Claim gate: Access approval gate. No scene work may proceed unless this passes.

```bash
python3 scripts/validate_access_review_note.py --note research/results/roundabouthd_access_review_20260705.md --require-approved
```

### 02_generate_scene_card

Enabled: false
Claim gate: Scene registration gate. The generated card still requires strict validation.
Blocked by: access review not approved

```bash
python3 scripts/build_scene_card_from_access_review.py --access-review research/results/roundabouthd_access_review_20260705.md --scene-id roundabouthd_candidate_scene --storage-path data/raw_videos/roundabouthd_candidate_scene.mp4 --output-card data/scenes/roundabouthd_candidate_scene.json --output-plan-json research/results/roundabouthd_candidate_scene_scene_card_plan.json --output-plan-md research/results/roundabouthd_candidate_scene_scene_card_plan.md --date 2026-07-05
```

### 03_validate_scene_card_strict

Enabled: false
Claim gate: Strict scene-card gate. Frame extraction must not start until this passes.
Blocked by: access review not approved

```bash
python3 scripts/validate_scene_card.py --card data/scenes/roundabouthd_candidate_scene.json --require-storage --strict
```

### 04_extract_frames

Enabled: false
Claim gate: Frame provenance gate. The manifest becomes evidence only if hashes and source metadata are present.
Blocked by: access review not approved

```bash
python3 scripts/extract_frames.py --video data/raw_videos/roundabouthd_candidate_scene.mp4 --out-dir data/frames/roundabouthd_candidate_scene --every-n-frames 60 --max-frames 20
```

### 05_build_readiness_report

Enabled: false
Claim gate: Readiness gate. The report states the maximum claim level before method comparison.
Blocked by: access review not approved

```bash
python3 scripts/build_scene_readiness_report.py --scene-card data/scenes/roundabouthd_candidate_scene.json --frame-manifest data/frames/roundabouthd_candidate_scene/manifest.json --output-json research/results/roundabouthd_candidate_scene_readiness_report.json --output-md research/results/roundabouthd_candidate_scene_readiness_report.md --date 2026-07-05
```

### 06_build_handoff_packet

Enabled: false
Claim gate: Handoff gate. The packet indexes evidence but does not create a higher claim level.
Blocked by: access review not approved

```bash
python3 scripts/build_handoff_packet.py --scene-id roundabouthd_candidate_scene --scene-card data/scenes/roundabouthd_candidate_scene.json --frame-manifest data/frames/roundabouthd_candidate_scene/manifest.json --readiness-report research/results/roundabouthd_candidate_scene_readiness_report.json --output-json research/results/roundabouthd_candidate_scene_handoff_packet.json --output-md research/results/roundabouthd_candidate_scene_handoff_packet.md --date 2026-07-05
```

### 07_validate_scene_intake_bundle

Enabled: false
Claim gate: Bundle exit gate. Method comparison should not start unless this passes.
Blocked by: access review not approved

```bash
python3 scripts/validate_scene_intake_bundle.py --scene-id roundabouthd_candidate_scene --access-review research/results/roundabouthd_access_review_20260705.md --scene-card data/scenes/roundabouthd_candidate_scene.json --frame-manifest data/frames/roundabouthd_candidate_scene/manifest.json --readiness-report research/results/roundabouthd_candidate_scene_readiness_report.json --handoff-packet research/results/roundabouthd_candidate_scene_handoff_packet.json --require-handoff --output-json research/results/roundabouthd_candidate_scene_intake_bundle.json --output-md research/results/roundabouthd_candidate_scene_intake_bundle.md --date 2026-07-05
```

### 08_record_execution_manifest

Enabled: false
Claim gate: Execution provenance gate. Record only after the workflow has actually run successfully.
Blocked by: access review not approved

```bash
python3 scripts/record_run_manifest.py --output research/run_manifests/roundabouthd_candidate_scene_post_approval_workflow_manifest.json --command 'post-approval scene workflow execution for roundabouthd_candidate_scene' --exit-code 0 --inputs research/results/roundabouthd_access_review_20260705.md data/raw_videos/roundabouthd_candidate_scene.mp4 data/scenes/roundabouthd_candidate_scene.json data/frames/roundabouthd_candidate_scene/manifest.json research/results/roundabouthd_candidate_scene_readiness_report.json research/results/roundabouthd_candidate_scene_handoff_packet.json research/results/roundabouthd_candidate_scene_intake_bundle.json --outputs data/scenes/roundabouthd_candidate_scene.json data/frames/roundabouthd_candidate_scene/manifest.json research/results/roundabouthd_candidate_scene_readiness_report.json research/results/roundabouthd_candidate_scene_handoff_packet.json research/results/roundabouthd_candidate_scene_intake_bundle.json research/run_manifests/roundabouthd_candidate_scene_post_approval_workflow_manifest.json --notes 'Post-approval scene workflow completed for roundabouthd_candidate_scene'
```
