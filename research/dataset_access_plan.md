# Dataset Access and Evaluation Plan

Date: 2026-07-04  
Purpose: Decide which datasets to pursue, what each can validate, and what access/licensing issues may appear.

## Dataset Selection Principle

Use unlabeled public traffic videos for early workflow testing only. Use benchmark datasets with calibration, speed, tracks, maps, or 3D boxes for claims.

Every clip, dataset subset, or lab video used in an experiment must be registered as a scene card under `data/scenes/` before calibration results are interpreted.

## Priority Tiers

### Tier 1: Immediate Local Testing

| Dataset / Input | Access | Validates | Notes |
|---|---|---|---|
| Lab-provided roadside videos | Need mentor/lab | Real target domain | Highest value if available |
| Public fixed traffic video | Easy, but may lack labels | frame extraction, visual homography, qualitative BEV | Do not use for strong quantitative claims |
| Manually annotated one-frame homography | Local | road-plane transform mechanics | Good first experiment |
| Manually annotated multi-frame homographies | Local | temporal stability and drift scoring | Required before claiming stable calibration |

### Tier 2: Calibration and Speed Benchmarks

| Dataset | Access | Validates | Action |
|---|---|---|---|
| BrnoCompSpeed | GitHub/data access may require dataset download steps | speed estimation and traffic-camera calibration context | Inspect dataset terms and size before downloading |
| BrnoCarPark / BoxCars-related data | May require separate access | vehicle vanishing point / deep_vp evaluation | Use if running deep_vp fully |

### Tier 3: Modern Roadside / V2X Validation

| Dataset | Access | Validates | Action |
|---|---|---|---|
| TUMTraf-V2X | Public site/dev kit, license constraints | roadside camera-LiDAR, 3D boxes, tracks, maps | Use if multimodal calibration is allowed |
| RCooper | Dataset site and GitHub | multi-roadside calibration folders, detection/tracking | Inspect calibration file format |
| RESOLVE | Registration required | latest roadside multimodal benchmark | Apply if project moves to multimodal validation |
| DAIR-V2X / V2X-Seq | GitHub/dataset | infrastructure perception and sequence forecasting | Use for V2X-style calibration and tracking |
| Interstate-24 3D | Dataset paper/source to inspect | multi-camera highway 3D tracking | Strong for trajectory extraction research |
| RoundaboutHD | GitHub/Hugging Face/archive | nonlinear urban multi-camera tracking | Good for roundabout/curved-road behavior |

### Tier 4: Downstream Behavior and Reward

| Dataset | Access | Validates | Action |
|---|---|---|---|
| highD | Application/terms | human highway trajectories, THW/TTC/lane changes | Use for reward-feature baselines |
| inD | Application/terms | intersection behavior | Use for behavior features |
| INTERACTION | Dataset access | interactive trajectory prediction and maps | Use for interaction/reward modeling |
| Argoverse 2 Motion / Waymo Open Motion | Account/license | large-scale motion prediction | Use after camera pipeline is mature |
| CARLA-generated data | Local simulator setup | controlled AV vs human-like labels | Useful when real AV labels are unavailable |
| AI City Challenge 2026 | Official challenge site | current transportation video tasks, anomaly reasoning, forecasting, cross-city detection | Track for benchmark trends; not a calibration ground truth by itself |

## Loop 1G Dataset Access Deltas

| Dataset / Source | Current Access Finding | Project Decision |
|---|---|---|
| BrnoCompSpeed | Official repo indicates large data and old Python 2 evaluation code. | Use for speed/calibration context; timebox full reproduction. |
| RCooper | Official repo data layout includes calibration folders such as `calib/lidar2cam` and `calib/lidar2world`. | Candidate for multimodal roadside validation. |
| RESOLVE | Official repo says data is available by registration and includes camera streams, multiple LiDAR resolutions, calibration text folders, detection, tracking, and cooperative perception code. | High-value future benchmark, but requires access, storage, and GPU plan. |
| AI City Challenge 2026 | Current page lists six ECCV 2026 tracks focused on Sim2Real, safety reasoning, anomaly reasoning, forecasting, and cross-city detection. | Trend source only unless a track provides calibration metadata. |

## Loop 1P Public Sample Intake Decision

Artifacts:

- `data/public_samples/public_sample_candidates.json`
- `scripts/score_public_sample_candidates.py`
- `research/results/public_sample_intake_scores_20260705.json`
- `research/results/public_sample_intake_decision_20260705.md`
- `research/loop_1p_public_sample_intake_decision.md`

Source-backed decision on 2026-07-05:

| Rank | Candidate | Intake Role | Main Blocker | Decision |
|---:|---|---|---|---|
| 0 | Lab-provided roadside video | target-domain data | access, privacy, unknown calibration/scale | use first if approval and scene-card metadata exist |
| 1 | RoundaboutHD | first public fallback | license/redistribution review | best immediate public scene for fixed-camera workflow smoke testing |
| 2 | BrnoCompSpeed | speed/calibration benchmark | license, access, storage, older evaluation stack | timebox after first scene workflow works |
| 3 | Interstate-24 3D | multi-camera trajectory benchmark | license and storage | use after simpler first scene if trajectory validation is needed |
| 4 | TUMTraf-V2X / RCooper | multimodal branch | scope, storage, license | use only if camera-LiDAR or cooperative perception becomes in scope |
| 5 | CityFlow / AI City sources | tracking/challenge context | calibration and license uncertainty | do not use as first calibration ground truth |

Operational rule: do not download or register any public data until license, access, storage, and privacy notes are recorded. After approval, create the scene card first, then extract frames, then build the readiness report.

## Loop 1Q Access Review Gate

Artifacts:

- `scripts/validate_access_review_note.py`
- `research/access_review_contract.md`
- `research/results/roundabouthd_access_review_20260705.md`
- `data/access_reviews/access_review.valid.example.md`
- `data/access_reviews/access_review.invalid.example.md`

Before downloading or registering a public sample, validate the access review:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md
```

Before any public data is downloaded, registered as a scene, extracted into frames, or displayed in figures, the approval gate must pass:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --require-approved
```

Current RoundaboutHD decision on 2026-07-05: `conditional`.

| Finding | Evidence | Consequence |
|---|---|---|
| RoundaboutHD has official GitHub, arXiv, and Bath archive records. | GitHub README, arXiv page, Bath archive record | source is credible enough for a formal access review |
| Bath archive lists an 8GB `RoundaboutHD.zip`, dataset DOI, version 1, and a file-entry license label. | `https://researchdata.bath.ac.uk/1574/` | download is technically possible but still not approved in this workspace |
| Video reuse, screenshots, derived overlays, redistribution, storage path, and privacy handling are not yet signed off. | `research/results/roundabouthd_access_review_20260705.md` | no download, scene card, frame extraction, or public display yet |

Approval request packet:

```bash
python3 scripts/build_access_approval_request.py \
  --access-review research/results/roundabouthd_access_review_20260705.md \
  --candidate-scores research/results/public_sample_intake_scores_20260705.json \
  --output-json research/results/roundabouthd_approval_request_20260705.json \
  --output-md research/results/roundabouthd_approval_request_20260705.md
```

The generated packet is the current mentor/data-steward question list. It has status `needs_decision` and does not authorize data ingestion.

## Loop 1U Post-Approval Workflow Planner

Artifacts:

- `scripts/plan_post_approval_scene_workflow.py`
- `research/post_approval_scene_workflow_contract.md`
- `research/loop_1u_post_approval_scene_workflow.md`
- `research/results/roundabouthd_post_approval_workflow_plan_20260705.json`
- `research/results/roundabouthd_post_approval_workflow_plan_20260705.md`

After approval and source storage exist, generate the full ingestion command sequence before running scene work:

```bash
python3 scripts/plan_post_approval_scene_workflow.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene> \
  --storage-path data/raw_videos/<scene>.mp4 \
  --output-json research/results/<scene>_post_approval_workflow_plan.json \
  --output-md research/results/<scene>_post_approval_workflow_plan.md
```

The planner must report `ready_to_execute` before scene-card generation, frame extraction, readiness reporting, handoff, or bundle validation begins. Current RoundaboutHD produces `blocked_access_review` because its review is conditional.

## Evaluation Mapping

| Research Claim | Required Evidence | Candidate Dataset |
|---|---|---|
| Homography improves speed estimation | speed ground truth or measured distances | BrnoCompSpeed, lab data |
| Temporal calibration reduces drift | synthetic perturbation plus stable ground truth | any fixed video with known homography |
| Camera-LiDAR calibration improves infrastructure perception | 3D boxes, calibration files | TUMTraf-V2X, RCooper, RESOLVE |
| Braking/reward features are physically meaningful | rectified trajectories plus speed/deceleration validation | lab video with measured distances, camera-to-satellite rectification, Brno-style speed data |
| Reward features are stable | world-coordinate trajectories | highD, inD, INTERACTION, lab calibrated tracks |
| AV-like behavior can be inferred | labels or controlled simulation | CARLA, known AV observations, NexusStreet-style data |

## Registration Workflow

For each approved video or dataset clip:

```bash
python3 scripts/plan_post_approval_scene_workflow.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene> \
  --storage-path data/raw_videos/<scene>.mp4 \
  --output-json research/results/<scene>_post_approval_workflow_plan.json \
  --output-md research/results/<scene>_post_approval_workflow_plan.md

python3 scripts/build_scene_card_from_access_review.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene> \
  --storage-path data/raw_videos/<scene>.mp4 \
  --output-card data/scenes/<scene>.json \
  --output-plan-json research/results/<scene>_scene_card_plan.json \
  --output-plan-md research/results/<scene>_scene_card_plan.md

python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene>.json \
  --require-storage \
  --strict

python3 scripts/extract_frames.py \
  --video data/raw_videos/<scene>.mp4 \
  --out-dir data/frames/<scene> \
  --every-n-frames 60 \
  --max-frames 20
```

Record `data/scenes/<scene>.json`, `data/frames/<scene>/manifest.csv`, `data/frames/<scene>/manifest.json`, and any license/access receipt in the loop manifest.

For public samples, also record the approved access-review note and its `--require-approved` validator result in the loop manifest.

Then generate the consolidated readiness report:

```bash
python3 scripts/build_scene_readiness_report.py \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-json research/results/<scene>_readiness_report.json \
  --output-md research/results/<scene>_readiness_report.md
```

The readiness report is required before method comparison or mentor-facing claims.

Finally, validate the full scene-intake bundle:

```bash
python3 scripts/validate_scene_intake_bundle.py \
  --scene-id <scene> \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --readiness-report research/results/<scene>_readiness_report.json \
  --handoff-packet research/results/<scene>_handoff_packet.json \
  --require-handoff \
  --output-json research/results/<scene>_intake_bundle.json \
  --output-md research/results/<scene>_intake_bundle.md
```

The bundle report is the required proof that access approval, scene registration, frame provenance, readiness, and handoff artifacts refer to the same scene.

## Data Governance Notes

- Do not redistribute raw datasets unless license allows it.
- Keep large datasets outside git.
- Record download date, dataset version, license, and access conditions.
- Validate scene-card structure, local storage path, and source-file checksum before reporting results.
- For non-commercial datasets, verify whether class/lab use is allowed.
- For traffic video involving public roads, check privacy requirements before sharing screenshots or clips.

## First Data Request Questions for Mentor

1. Can we access actual lab roadside camera videos?
2. Do those videos include calibration files, maps, LiDAR, radar, or surveyed points?
3. Are there known autonomous vehicles in any footage?
4. Are there data-sharing restrictions?
5. What downstream quantity matters most: speed, tracks, lane position, behavior, or AV identification?
