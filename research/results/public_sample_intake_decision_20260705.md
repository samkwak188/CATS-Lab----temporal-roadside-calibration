# Public Sample Intake Decision

Date: 2026-07-05
Registry: data/public_samples/public_sample_candidates.json

## Ranked Candidates

| Rank | Source | Decision | Raw | Readiness | Band | Blockers | First Use |
|---:|---|---|---:|---:|---|---|---|
| 1 | RoundaboutHD | priority_1_public_candidate | 12 | 10 | strong_candidate | license review | Immediate public fallback for scene-card, frame extraction, camera-model file inspection, tracking/geometry smoke tests, and visual-review packet generation. |
| 2 | Interstate-24 3D | priority_3_trajectory_ground_truth_after_access | 14 | 10 | strong_candidate | license review, storage plan | Use after RoundaboutHD or lab data if the research question shifts to highway-scale trajectories or multi-camera consistency. |
| 3 | TUMTraf-V2X | multimodal_branch_candidate | 14 | 9 | strong_candidate | storage plan, not direct fixed-video candidate | Use if the project branch explicitly includes multimodal camera-LiDAR calibration or infrastructure 3D detection. |
| 4 | CityFlow / AI City Challenge lineage | tracking_benchmark_not_first_calibration | 10 | 8 | conditional_candidate | license review | Use as tracking benchmark context after the first calibrated scene exists. |
| 5 | BrnoCompSpeed | priority_2_speed_benchmark_timeboxed | 14 | 8 | strong_candidate | license review, access approval, storage plan | Timeboxed benchmark inspection and small-subset evaluation after confirming download terms and avoiding a full 200 GB pull unless needed. |
| 6 | Lab-provided roadside camera video | priority_0_if_available | 8 | 6 | conditional_candidate | license review | Primary scene-card candidate if actual footage, access terms, storage path, checksum, and privacy status can be recorded. |
| 7 | RCooper | multimodal_branch_candidate | 12 | 5 | strong_candidate | license review, storage plan, not direct fixed-video candidate | Inspect calibration folders for a future multimodal branch, not first public video ingestion. |
| 8 | AI City Challenge 2026 Track 3 source pool | trend_source_not_calibration_ground_truth | 5 | -5 | defer | license review, not direct fixed-video candidate, no calibration or geometry, no metric scale or world coordinates | Monitor for public CCTV samples and task framing; do not use as first calibration ground truth. |

## Recommendation

Use RoundaboutHD as the first public fallback only after resolving: license review. Keep lab footage as priority 0 if it becomes available with access terms.

## Scoring Note

Raw score estimates validation value. Readiness score subtracts penalties for unresolved license, access, storage, direct-video, calibration, and metric-scale blockers.
