# Method Matrix

Date: 2026-07-05  
Purpose: Convert the broad literature list into concrete baseline decisions.

## Baseline Readiness

| Method | Repo / Source | Input Needed | Output | Setup Risk | Research Value | Current Status |
|---|---|---|---|---|---|---|
| Manual homography | Local script + OpenCV | 4+ image/world point pairs | `H_img_to_ground`, reprojection error | Low | Very high | Scaffolded |
| Homography stability scoring | Local script, `scripts/score_homography_stability.py` | 1+ homography JSON files; 2+ for drift | Anchor displacement and consecutive drift metrics | Low | Very high | Scaffolded |
| Synthetic homography perturbation | Local script, `scripts/perturb_homography.py` | Existing homography JSON | Controlled shifted/rotated/scaled homography variants | Low | Medium-high | Scaffolded |
| Trajectory feature sensitivity | Local script, `scripts/analyze_trajectory_sensitivity.py` | Image tracks plus 1+ homography JSON files | speed, acceleration, TTC/THW, position/speed deltas | Low | High | Scaffolded |
| External source index | Local script, `scripts/build_external_source_index.py` | structured primary-source registry | decision bands, claim boundaries, source readiness, provenance | Low | Very high | Scaffolded |
| First-wave readiness packets | Local script, `scripts/build_first_wave_readiness_packets.py` | external source index and first-wave baseline config | method blockers, required output fields, command templates, claim gates | Low | Very high | Scaffolded |
| Repo attempt packet gate | Local script, `scripts/build_repo_attempt_packet.py` and `scripts/validate_repo_attempt_packet.py` | readiness packet plus scene/run/output artifacts | readiness-bound attempt packet, artifact checklist, completed-output validation | Low | Very high | Scaffolded |
| Comparison readiness gate | Local script, `scripts/build_comparison_readiness_report.py` and `scripts/validate_comparison_readiness_report.py` | scene artifacts, local controls, visual review, stability, downstream sensitivity, completed repo-attempt packets | Level 5 comparison gate with same-frame check and claim policy | Low | Very high | Scaffolded |
| Paper evaluation matrix | Local script, `scripts/build_paper_evaluation_matrix.py` and `scripts/validate_paper_evaluation_matrix.py` | source index, first-wave readiness, comparison readiness, claim rubric, benchmark protocol, method matrix, evidence ledger | paper sections, tables, figures, metrics, validators, allowed wording, forbidden wording, and current claim ceiling | Low | Very high | Scaffolded |
| Post-approval scene workflow | Local script, `scripts/plan_post_approval_scene_workflow.py` | approved access review, scene ID, source video path | ordered ingestion command plan with gates and provenance | Low | Very high | Scaffolded |
| Scene readiness report | Local script, `scripts/build_scene_readiness_report.py` | scene card, frame manifest, optional annotations/results | lane statuses, claim ceiling, next commands | Low | Very high | Scaffolded |
| Visual review note | Local script, `scripts/validate_visual_review_note.py` | BEV/overlay/horizon review note | accept/revise/reject signoff and failure modes | Low | Very high | Scaffolded |
| Handoff packet | Local script, `scripts/build_handoff_packet.py` | scene artifacts and reports | artifact index, claim ceiling, missing next actions | Low | Very high | Scaffolded |
| OpenCV checkerboard | OpenCV docs | Checkerboard images | `K`, distortion | Low | Medium | Not started |
| GeoCalib | https://github.com/cvg/GeoCalib | Keyframes | Intrinsics, gravity, horizon/grid visualization | Medium | Very high | Source indexed, first-wave, packet template ready, run-plan contract ready |
| AnyCalib | https://github.com/javrtg/AnyCalib | Keyframes | Intrinsics for selected camera model | Medium | Very high | Source indexed, first-wave, packet template ready, run-plan contract ready |
| Perspective Fields | https://github.com/jinlinyi/PerspectiveFields | Keyframes | Up vectors, latitude, calibration cues | Medium | High | Source verified |
| SOFI | https://github.com/SebastianJanampa/SOFI | Images + line segment pipeline | Zenith VP, horizon, FoV | Medium-high | High | Source verified |
| CTRL-C | https://github.com/jwlee-vcl/CTRL-C | Image + line segments | Vanishing points, focal length/FoV, horizon-related outputs | Medium-high | Medium | Source verified, reference |
| deep_vp | https://github.com/kocurvik/deep_vp | Traffic frames/video, pretrained model/data | Vehicle VPs, calibration geometry | Medium-high | Very high | Source indexed, first-wave preview, packet template ready, run-plan contract ready |
| TrafficLab-3D | https://github.com/duy-phamduc68/TrafficLab-3D | CCTV video + map image | Projection, tracking, speed, visualization | Medium | High workflow value | Source verified |
| Camera-to-satellite braking analysis | https://arxiv.org/abs/2601.17558 | Fixed traffic video + satellite orthoimage + detections | Speed, deceleration, braking severity | Medium | High downstream value | Paper verified |
| WildCamera | https://github.com/ShngJZ/WildCamera | Keyframes + model weights | 4-DoF intrinsics | High | Medium | Source verified, defer |
| DiffCalib | https://github.com/zjutcvg/DiffCalib | Keyframes + GPU | Intrinsics | High | Medium | Defer |
| DM-Calib | https://github.com/JunyuanDeng/DM-Calib | Keyframes + GPU | Pinhole intrinsics | High | Medium | Defer |
| CalibAnyView | https://arxiv.org/abs/2605.14615 | Multi-view/video images | Intrinsics + gravity | Unknown | High future value | Track, no code confirmed |

## Loop 1G Decision Bands

Loop 1V source-index result: `research/results/external_source_index_20260705.md` makes the current first-wave external baseline order explicit: GeoCalib, AnyCalib, then deep_vp preview. RoundaboutHD remains blocked by access approval. AI City 2026 remains a watchlist source, not calibration evidence by itself.

Loop 1W readiness result: `research/results/first_wave_baseline_readiness_20260705.md` defines the minimum output requirements and forbidden claim language for GeoCalib, AnyCalib, and deep_vp before any method can move from source indexed to attempted.

Loop 1X packet-gate result: `research/loop_1x_repo_attempt_packet_gate.md` adds readiness-bound repo-attempt packet templates for GeoCalib, AnyCalib, and deep_vp. A first-wave method cannot be marked locally attempted until the packet passes `scripts/validate_repo_attempt_packet.py --require-complete`.

Loop 1Y comparison-gate result: `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md` defines the Level 5 entry condition. The current RoundaboutHD candidate remains `blocked_missing_scene_evidence`, and no external output may be compared until `scripts/validate_comparison_readiness_report.py --require-comparison` passes.

Loop 1Z paper-matrix result: `research/results/paper_evaluation_matrix_20260705.md` maps Levels 0 through 8 to paper sections, tables, plots, metrics, validators, allowed wording, and forbidden wording. The current maximum reportable claim level is 1, so paper-facing empirical real-scene claims remain blocked.

| Band | Method / Source | Why | Preconditions |
|---|---|---|---|
| Run immediately after real frames | Manual homography, temporal stability scoring | Required control for all claims | strict scene card, frame manifest, annotations |
| Run first deep baseline | GeoCalib | Official repo, intrinsics plus gravity, multi-image shared-intrinsics path | same extracted frames, install approval |
| Run second deep baseline | AnyCalib | Camera-model and distortion coverage beyond pinhole | same extracted frames, install approval |
| Run first traffic-specific baseline | deep_vp preview | Vehicle vanishing points directly match traffic-camera assumptions | traffic frames with visible vehicles, model setup |
| Run if map imagery exists | TrafficLab-3D and camera-to-satellite homography branch | Converts calibration into speed, orientation, braking, and safety features | satellite/map image and matching video |
| Timebox only | BrnoCompSpeed full evaluation | Valuable speed benchmark but large and old-code setup | storage, dataset access, Python 2 isolation |
| Defer to multimodal branch | TUMTraf-V2X, RCooper, RESOLVE, MamV2XCalib, UniCalib | Best for ground-truth-like camera-LiDAR validation | approved dataset access and GPU/storage plan |
| Watch only | CalibAnyView | Strong future multi-view direction; no code confirmed in this loop | public implementation or reimplementation scope |

## Method Selection Rules

- If the task is speed/trajectory extraction, prioritize homography and traffic-specific VP methods over intrinsic-only methods.
- If the camera is wide-angle/fisheye, include AnyCalib, GeoCalib distorted mode, Manhattan Deep Calib, or wide-angle traffic calibration references.
- If map/satellite imagery is available, include homography-to-map workflows such as TrafficLab-3D.
- If LiDAR/V2X data is available, use TUMTraf-V2X, RCooper, RESOLVE, or MamV2XCalib-style supervision.
- If AV labels are absent, do not claim true AV identification. Use AV-like behavior inference.

## Minimum Baseline Sequence

1. Manual road-plane homography.
2. Homography stability scoring across frames or clips.
3. GeoCalib on same frame set.
4. AnyCalib on same frame set.
5. Traffic VP baseline: deep_vp or simpler line/vehicle-motion VP.
6. Downstream trajectory feature sensitivity to calibration perturbation.
