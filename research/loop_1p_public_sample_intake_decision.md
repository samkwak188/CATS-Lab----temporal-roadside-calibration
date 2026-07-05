# Loop 1P: Public Sample Intake Decision

Date: 2026-07-05  
Status: implemented, regression-tested, no dataset downloaded  
Primary outputs:

- `data/public_samples/public_sample_candidates.json`
- `scripts/score_public_sample_candidates.py`
- `research/results/public_sample_intake_scores_20260705.json`
- `research/results/public_sample_intake_decision_20260705.md`

## Objective

Convert the open data blocker into a defensible intake decision. The project still needs either lab-provided fixed-roadside video or an approved public fixed-roadside sample before empirical calibration claims can advance beyond local tooling and synthetic fixtures.

Loop 1P does not claim reproduction, calibration accuracy, or dataset access. It creates a source-backed candidate registry, an auditable scoring script, and a future goal for first-scene registration.

## Source Review

Sources were checked on 2026-07-05. The evidence below is limited to official project pages, official repositories, or primary paper pages.

| Candidate | Source | Relevant Evidence | Decision |
|---|---|---|---|
| Lab-provided roadside video | internal source, not yet approved | Target domain is highest value if access terms, storage path, checksum, privacy status, and calibration/scale metadata can be recorded. | Priority 0 if available. |
| RoundaboutHD | https://github.com/siri-rouser/RoundaboutHD | Official repo describes 40 minutes of 4K multi-camera roundabout traffic, labeled videos, tracking outputs, and camera modeling files. | Priority 1 public fallback. |
| BrnoCompSpeed | https://github.com/JakubSochor/BrnoCompSpeed | Official repo provides a traffic speed dataset context, videos/masks/screenshots/ground-truth pickle files, calibration-aware output schema, Python 2 evaluation code, and large-data warning. | High-value speed benchmark, but timebox after access and storage review. |
| Interstate-24 3D | https://github.com/I24-MOTION/I24-3D-dataset | Official repo describes 4K 30 FPS multi-camera highway footage, 3D boxes, homography utilities, and substantial storage/decoding requirements. | Strong trajectory benchmark after simpler first scene. |
| TUMTraf-V2X | https://tum-traffic-dataset.github.io/tumtraf-v2x/ | Official page lists roadside cameras, infrastructure LiDAR, HD maps, OpenLABEL annotations, benchmark tasks, and CC BY-NC-SA 4.0 terms. | Multimodal branch candidate, not first monocular video fallback. |
| RCooper | https://github.com/AIR-THU/DAIR-RCooper | Official repo exposes cooperative roadside data structure with `calib/lidar2cam` and `calib/lidar2world` folders. | Multimodal branch candidate after monocular loop. |
| CityFlow / AI City lineage | https://arxiv.org/abs/1903.09254 | Primary paper describes multi-camera traffic videos, identities, boxes, and camera geometry/calibration information. | Tracking context, not first calibration source. |
| AI City Challenge 2026 | https://www.aicitychallenge.org/ | Official page lists current ECCV 2026 challenge tracks including anomalous events, traffic forecasting, and cross-city object detection. | Trend/source-discovery only unless track metadata includes calibration. |

## Scoring Model

The candidate registry scores:

- fixed-roadside video fit
- calibration or geometry metadata
- metric scale or world coordinates
- speed ground truth
- tracks or boxes
- access friction
- storage risk
- license status
- privacy risk

The script reports two scores:

- Raw score: approximate scientific validation value.
- Readiness score: raw score minus penalties for blockers such as unresolved license, high access friction, high storage risk, non-direct video fit, missing calibration, or missing metric scale.

This distinction is important. BrnoCompSpeed and Interstate-24 3D have strong validation value, but the first public loop should minimize access and storage friction.

## Ranked Outcome

Generated artifact: `research/results/public_sample_intake_decision_20260705.md`

| Rank | Candidate | Raw Score | Readiness Score | Blockers | Practical Interpretation |
|---:|---|---:|---:|---|---|
| 1 | RoundaboutHD | 12 | 10 | license review | Best immediate public fallback after license/redistribution review. |
| 2 | Interstate-24 3D | 14 | 10 | license review, storage plan | Strong trajectory evidence, heavier than necessary for first single-scene loop. |
| 3 | TUMTraf-V2X | 14 | 9 | storage plan, not direct fixed-video candidate | Strong if the project moves into multimodal roadside calibration. |
| 4 | CityFlow / AI City lineage | 10 | 8 | license review | Useful tracking context, weaker for calibration-first validation. |
| 5 | BrnoCompSpeed | 14 | 8 | license review, access approval, storage plan | Best speed benchmark, but not the first lightweight sample. |
| 6 | Lab-provided roadside video | 8 | 6 | license review | Priority 0 if actually approved; current metadata is unknown. |
| 7 | RCooper | 12 | 5 | license review, storage plan, not direct fixed-video candidate | Future multimodal branch. |
| 8 | AI City Challenge 2026 Track 3 source pool | 5 | -5 | license review, not direct fixed-video candidate, no geometry, no metric scale | Track only for trends and possible future source discovery. |

## Decision

Use lab-provided fixed-roadside footage first if the lab can provide approval, privacy terms, source storage path, checksum, and either calibration metadata or measurable road-plane scale.

If lab footage remains unavailable, use RoundaboutHD as the first public fallback after license and redistribution review. It is the best first public scene because it combines direct traffic-camera video, camera modeling artifacts, and tracking outputs while avoiding the heavier first-loop cost of BrnoCompSpeed or Interstate-24 3D.

BrnoCompSpeed remains the strongest speed/calibration benchmark, but it should be handled as a separate timeboxed benchmark loop after the first scene-card and readiness workflow have been proven. Interstate-24 3D should be used when the research question requires multi-camera 3D trajectory validation. TUMTraf-V2X and RCooper belong to a multimodal branch, not the first monocular fixed-camera scene.

## Future Goal Setup

Future goal: **Loop 2A: First Real Scene Registration and Readiness Packet**

Entry condition:

- lab footage approval exists, or RoundaboutHD license/access review is accepted

Required outputs:

- `data/scenes/<scene_id>.json` with strict scene-card validation
- local source-file checksum or documented external receipt
- `data/frames/<scene_id>/manifest.json`
- `research/results/<scene_id>_readiness_report.json`
- `research/results/<scene_id>_readiness_report.md`
- initial visual-review note if any geometry artifact is produced
- generated handoff packet for mentor review

Loop 2A exit criteria:

- scene-card validation passes with `--require-storage --strict`
- frame extraction manifest contains hashes and provenance
- scene readiness report states the current claim ceiling
- no calibration, speed, trajectory, or AV-like behavior claim exceeds the readiness report

## Verification

Verification commands for this loop:

```bash
python3 scripts/score_public_sample_candidates.py --help
python3 scripts/score_public_sample_candidates.py \
  --candidates data/public_samples/public_sample_candidates.json \
  --output-json research/results/public_sample_intake_scores_20260705.json \
  --output-md research/results/public_sample_intake_decision_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/score_public_sample_candidates.py scripts/run_regression_checks.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
```

Claim status after Loop 1P:

- Source research: Level 0, source-backed decision only.
- Local tooling: Level 1, scorer and regression checks pass.
- Real-scene evidence: not achieved.
- Calibration or trajectory evidence: not achieved.
