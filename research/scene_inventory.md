# Scene and Dataset Inventory

Date: 2026-07-04  
Status: no real scene has been registered yet

## Inventory Rules

Every dataset or video scene used in this project needs a scene card before results are interpreted.

Use the canonical JSON template at `data/scenes/scene_card.template.json`. `data/scenes/scene_card.invalid.example.json` is the negative fixture used by regression checks.

Validate real scene cards before interpretation:

```bash
python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene>.json \
  --require-storage \
  --strict
```

Frame extraction must also produce `data/frames/<scene>/manifest.csv` and `data/frames/<scene>/manifest.json`. The JSON manifest is the provenance-bearing audit artifact and includes extracted-frame hashes.

## Scene Card Fields

The required JSON fields are:

```text
scene_id
owner_source
access_status
license_terms
receipt_date
storage_path
checksum
privacy_status
redistribution_allowed
camera_type
resolution
fps
duration
fixed_ptz_unknown
lens_type
weather_lighting
road_type
known_distances
calibration_files
map_satellite_available
lidar_radar_gps_available
ground_truth_speed
ground_truth_tracks
known_av_labels
allowed_outputs
notes
```

## Current Registered Scenes

| Scene ID | Source | Status | Storage Path | Calibration Evidence | Notes |
|---|---|---|---|---|---|
| none | none | no real scene registered | none | none | current outputs are template/synthetic only |

## Candidate Intake Status

Loop 1P selected the next data path but did not register a scene.

| Candidate | Intake Status | Required Before Scene Card |
|---|---|---|
| Lab-provided roadside video | priority 0 if available | data-owner approval note or access review, privacy terms, storage path, checksum, calibration/scale status |
| RoundaboutHD | first public fallback, currently conditional | access review must pass `--require-approved`, selected clip/subset path, storage plan |
| BrnoCompSpeed | later speed benchmark | access review, access approval, storage plan, license review, evaluation conversion plan |
| Interstate-24 3D | later trajectory benchmark | access review, license review, storage plan, scope decision |

Candidate scoring artifacts:

- `data/public_samples/public_sample_candidates.json`
- `research/results/public_sample_intake_decision_20260705.md`

Access review artifacts:

- `research/access_review_contract.md`
- `research/access_approval_request_contract.md`
- `research/scene_card_generation_contract.md`
- `research/post_approval_scene_workflow_contract.md`
- `research/results/roundabouthd_access_review_20260705.md`
- `research/results/roundabouthd_approval_request_20260705.md`
- `research/results/roundabouthd_post_approval_workflow_plan_20260705.md`
- `research/scene_intake_bundle_contract.md`

## First Scene Acceptance Gate

Before claiming real calibration progress, the first scene must have:

- approved access review or lab data-owner approval
- post-approval workflow plan with `workflow_status=ready_to_execute`
- generated or manually authored scene card derived from the approved access scope
- validated scene-card JSON under `data/scenes/`
- storage path
- source/owner
- access terms
- checksum that matches the stored source file when applicable
- privacy status
- frame extraction `manifest.json` with provenance and frame hashes
- readiness report JSON and Markdown
- handoff packet if the scene is going to mentor review
- scene-intake bundle report from `scripts/validate_scene_intake_bundle.py`
- at least one validated annotation file
- homography output
- stability output if two or more frames are annotated
