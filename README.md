# CATS Lab  -  Roadside Camera Calibration for Traffic & AV-Like Behavior Analysis

Calibrate fixed roadside surveillance video, recover world-coordinate vehicle tracks, then derive speed / gap / TTC / behavior features. Calibration is the geometric foundation; the research question is whether **temporal (sequence-based) calibration** is more stable and downstream-useful than single-frame calibration.

```
video frames -> camera calibration -> world-coordinate tracks
             -> speed / accel / lane / gap / TTC / THW
             -> reward / behavior modeling -> AV-like behavior inference
```

**Status:** first real-scene results reached **Level 4 / 8** (temporal drift detection) on real footage. Metric scale is still assumed, so Level 6 (metric analytics) is deliberately blocked. Full ladder in [research/claim_evidence_rubric.md](research/claim_evidence_rubric.md).

---

## Research question & hypothesis
- **Q:** Can sequence-based calibration improve geometry stability and downstream trajectory quality vs single-frame / static-clip calibration?
- **Hypothesis:** aggregating weak cues across frames (trajectories, vanishing points, road lines, motion, speed priors) yields more stable geometry, hence less noisy speed/behavior estimates.

## What's done

### 1. Reproducibility infrastructure (Loops 1A-1Z, synthetic/template only)
- Pipeline scripts + single regression suite: `scripts/run_regression_checks.py`.
- Provenance on every generated output (UTC time, argv, cwd, input/output hashes, package versions).
- Strict scene-card validation, claim-evidence rubric (Levels 0-8), per-loop run manifests.
- External method/dataset scan: GeoCalib, AnyCalib, deep_vp, BrnoCompSpeed, RoundaboutHD, AI City Challenge (source-inspected, not yet run).

### 2. First real scene (Loop 2) - `chiangmai_intersection` (Wikimedia Commons, CC BY-SA 4.0)
Ran the full pipeline on real pixels for the first time:

| Arm | Result | Level |
|---|---|---|
| Scene ingestion | strict-validated scene card, checksum verified, 29 frames w/ provenance | 2 |
| Single-frame geometry | homography from 4 real road points; independent stop-line check lands within **4 cm** of Y=0 | 3 |
| Temporal stability | ORB+RANSAC (1686 inliers): **~33 px camera drift over 12 s** -> **~1.2 m** median ground error | 4 |
| Downstream sensitivity | that drift alone -> **1.16 m** position RMSE, **0.70 m/s** speed error | illustrative |

**Key finding:** a nominally "fixed" camera drifts measurably (~33 px / 12 s). Reusing a single static calibration accrues ~1.2 m / ~0.7 m/s error  -  direct support for the temporal-calibration hypothesis.

Details: [research/results/loop_02_chiangmai_intersection_first_real_scene.md](research/results/loop_02_chiangmai_intersection_first_real_scene.md)  |  overlay: [outputs/homography/chiangmai_intersection_overlay.png](outputs/homography/chiangmai_intersection_overlay.png)

## Honest limits (read before citing any number)
- **Scale is assumed** (nominal 12x8 m rectangle), no ground-truth distances -> **no metric-speed claim**. The ~33 px image drift is the only scale-independent, hard measurement.
- **Near-field calibration only**; the mid-field traffic lanes are not covered (a real vehicle track projected past the homography horizon).
- **No learned baselines run yet**  -  GeoCalib/AnyCalib/deep_vp are source-inspected (Level 0), not reproduced.

## Repo layout
```
camera_calibration_deep_research_plan.md   # main goal + method design
scripts/            # pipeline + validators + regression (30+ .py)
data/               # raw_videos, frames, scenes, annotations
outputs/            # homography, trajectory_sensitivity, reports
research/           # results/, run_manifests/, loop_log.md, rubric, board (60+ .md)
experiments/        # loop_01..loop_04 notes
```

## Reproduce (Loop 2)
Requires Python 3.9+, `opencv-python`, `numpy`.
```bash
# 1. ingest + validate scene, extract frames
python3 scripts/validate_scene_card.py --card data/scenes/chiangmai_intersection.json --require-storage --strict
python3 scripts/extract_frames.py --video data/raw_videos/chiangmai_intersection.ogv \
  --out-dir data/frames/chiangmai_intersection --every-n-frames 15 --ext png --overwrite

# 2. homography (single frame)
python3 scripts/validate_homography_points.py --points data/annotations/homography_points.chiangmai_intersection.json
python3 scripts/compute_homography.py --points data/annotations/homography_points.chiangmai_intersection.json \
  --output outputs/homography/chiangmai_intersection_homography.json

# 3. temporal stability (t=1s vs t=13s)
python3 scripts/score_homography_stability.py \
  --results outputs/homography/chiangmai_intersection_homography.json \
            outputs/homography/chiangmai_intersection_homography_t13.json \
  --anchors data/annotations/stability_anchors.chiangmai_intersection.json \
  --output outputs/homography/chiangmai_intersection_stability.json

# 4. downstream sensitivity to drift
python3 scripts/analyze_trajectory_sensitivity.py \
  --tracks data/annotations/vehicle_tracks.chiangmai_intersection_probe.json \
  --homographies outputs/homography/chiangmai_intersection_homography.json \
                 outputs/homography/chiangmai_intersection_homography_t13.json \
  --output outputs/trajectory_sensitivity/chiangmai_intersection_sensitivity.json --longitudinal-axis 0 1

# regression (all scripts)
python3 scripts/run_regression_checks.py
```
Note: the `raw_videos/*.ogv` clip is not committed (size/license). Re-download from the source URL in the scene card.

## Claim ladder (current ceiling = 4)
0 source  |  1 smoke test  |  2 scene ingestion  |  3 single-frame geometry  |  **4 temporal stability [HERE]**  |  5 learned-baseline comparison  |  6 metric analytics  |  7 research contribution  |  8 AV-like behavior.

## Next steps (priority order)
1. **Mid-field road-plane calibration**  -  add far points on the receding lanes so real vehicle tracks project sanely.
2. **Get real scale**  -  one measured in-scene distance *or* an approved ground-truth dataset (e.g. BrnoCompSpeed). Unlocks Level 6 metric speed.
3. **Learned baselines**  -  run GeoCalib / AnyCalib / deep_vp on the same frames -> Level 5 fair comparison.
4. **Downstream**  -  only after real metric tracks exist: behavior features, then AV-like inference (Levels 7-8).

## Key documents
- [camera_calibration_deep_research_plan.md](camera_calibration_deep_research_plan.md)  -  goal, method matrix, output targets
- [research/loop_log.md](research/loop_log.md)  -  full plan/apply/verify trail (Loops 1A-2)
- [research/active_research_board.md](research/active_research_board.md)  -  lane status + next artifacts
- [research/claim_evidence_rubric.md](research/claim_evidence_rubric.md)  -  what may be claimed at each level
