# Research Loop Log

This log records what was planned, implemented, applied, verified, and repeated.

## Loop 0: Operational Research Setup

Date: 2026-07-04

### Plan

- Convert the existing research plan into an operational workflow.
- Create a source evidence ledger.
- Create a reproducible baseline scaffold for frame extraction and manual homography.
- Verify local scripts can at least expose their command-line interfaces without network access.

### Implement

- Added `research/evidence_ledger.md`.
- Added baseline scripts under `scripts/`.
- Added `experiments/loop_01_manual_homography/README.md`.
- Added `data/annotations/homography_points.template.json`.

### Apply

No dataset has been applied yet. The next concrete application is to place one fixed-camera traffic video under `data/raw_videos/` and extract frames with `scripts/extract_frames.py`.

### Verify

Verification commands for this loop:

```bash
python3 scripts/extract_frames.py --help
python3 scripts/compute_homography.py --help
python3 scripts/compute_homography.py \
  --points data/annotations/homography_points.template.json \
  --output outputs/homography/template_homography.json
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py
```

### Result

Loop 0 creates the research machinery. It does not yet claim a real calibration result.

Verified evidence:

- `extract_frames.py --help` prints the expected CLI.
- `compute_homography.py --help` prints the expected CLI.
- Template homography smoke test wrote `outputs/homography/template_homography.json`.
- Template reprojection error is approximately zero because the four synthetic point pairs are exactly planar correspondences.
- Template BEV image was not written because `data/frames/example/frame_000000.jpg` is a placeholder path.
- Python syntax compilation passed when bytecode cache was redirected to `/private/tmp/cats_pycache`.

### Next Loop

Loop 1 should apply manual homography to a real or sample traffic frame:

1. Add one video to `data/raw_videos/`.
2. Extract frames.
3. Pick at least four road-plane correspondences.
4. Compute homography and reprojection error.
5. Save BEV visualization if the image and output bounds are provided.

## Loop 1A: Research Expansion and Homography Quality Gate

Date: 2026-07-04

### Plan

- Expand the research workspace beyond a planning document.
- Add mentor-ready annotated bibliography and source interpretation.
- Add repo runbook and dataset access plan.
- Add a conference/challenge watchlist.
- Add validation tooling for homography point annotations.

### Implement

- Added `research/annotated_bibliography.md`.
- Added `research/repo_runbook.md`.
- Added `research/dataset_access_plan.md`.
- Added `research/conference_challenge_watchlist.md`.
- Added `scripts/validate_homography_points.py`.
- Added `data/annotations/homography_points.degenerate.example.json` as a negative-test fixture.
- Updated `experiments/loop_01_manual_homography/README.md` to require annotation validation before homography computation.

### Apply

Applied the validator to:

- `data/annotations/homography_points.template.json`
- `data/annotations/homography_points.degenerate.example.json`

### Verify

Verification commands:

```bash
python3 scripts/validate_homography_points.py --help
python3 scripts/validate_homography_points.py \
  --points data/annotations/homography_points.template.json
python3 scripts/validate_homography_points.py \
  --points data/annotations/homography_points.degenerate.example.json
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py
```

Verified evidence:

- The validator CLI prints expected help.
- The template point file passes geometry validation and warns only that the placeholder image path does not exist.
- The degenerate fixture fails validation because both point sets are collinear.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.

### Result

Loop 1A adds research depth and prevents a common calibration failure: computing a homography from duplicate, collinear, missing, or otherwise invalid point annotations. It still does not claim a real traffic-camera calibration because no real frame/video has been applied.

### Next Loop

Loop 1B should apply the manual homography workflow to an actual traffic frame, then save the homography, reprojection metrics, and BEV image.

## Loop 1B: Temporal Benchmark Protocol and Stability Scoring

Date: 2026-07-04

### Plan

- Refresh primary-source evidence with current 2026 calibration, roadside, and traffic-analysis sources.
- Convert the future research direction into a benchmark protocol.
- Add a local metric for temporal homography stability.
- Keep the workflow usable without requiring a heavy deep-learning repo install.

### Implement

- Added `research/benchmark_protocol.md`.
- Added `experiments/loop_02_temporal_stability/README.md`.
- Added `scripts/score_homography_stability.py`.
- Updated `research/evidence_ledger.md` with camera-to-satellite braking analysis, roadside spatial synchronization, and sensor-assisted calibration sources.
- Updated `research/method_matrix.md`, `research/repo_runbook.md`, `research/dataset_access_plan.md`, `research/annotated_bibliography.md`, and `research/conference_challenge_watchlist.md`.

### Apply

Applied the stability scorer to the existing template homography result as a smoke test. This does not claim real temporal stability because only one template homography exists.

### Verify

Verification commands:

```bash
python3 scripts/score_homography_stability.py --help
python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json \
  --output outputs/homography/template_stability.json
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py
```

Verified evidence:

- The stability scorer CLI prints expected help.
- The template smoke run wrote `outputs/homography/template_stability.json`.
- The template stability result uses 4 inferred anchors and reports zero displacement against itself.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- A scan for open-task markers and non-ASCII drift found no matches in the checked research, script, experiment, and annotation paths.

### Result

Loop 1B creates the bridge from single-frame calibration to the actual research question: temporally stable roadside geometry for traffic behavior analysis. The next real experiment still requires a fixed roadside video or approved public sample download.

### Next Loop

Loop 2 should use real footage:

1. Add or download one fixed roadside video.
2. Extract frames.
3. Annotate at least two frames or clips.
4. Compute homographies.
5. Score temporal stability.
6. Begin GeoCalib/AnyCalib reproduction on the same frames if dependency installation is approved.

## Loop 1C: Controlled Synthetic Homography Drift

Date: 2026-07-04

### Plan

- Continue making progress despite the absence of real fixed-roadside footage.
- Add a controlled drift fixture to test the temporal stability metrics.
- Generate perturbed homography outputs from the existing template result.
- Score the perturbations on both annotation anchors and grid anchors.
- Write an analysis note that clearly separates synthetic sensitivity from real calibration evidence.

### Implement

- Added `scripts/perturb_homography.py`.
- Added `experiments/loop_03_synthetic_drift/README.md`.
- Added `research/results/synthetic_homography_drift_analysis.md`.
- Updated `research/evidence_ledger.md`, `research/benchmark_protocol.md`, `research/repo_runbook.md`, `research/method_matrix.md`, and `research/annotated_bibliography.md`.

### Apply

Generated controlled variants:

```bash
python3 scripts/perturb_homography.py \
  --input outputs/homography/template_homography.json \
  --output outputs/homography/template_shift_x_5px.json \
  --label shift_x_5px \
  --image-translate 5 0 \
  --normalize

python3 scripts/perturb_homography.py \
  --input outputs/homography/template_homography.json \
  --output outputs/homography/template_shift_y_10px.json \
  --label shift_y_10px \
  --image-translate 0 10 \
  --normalize

python3 scripts/perturb_homography.py \
  --input outputs/homography/template_homography.json \
  --output outputs/homography/template_rotate_0_5deg.json \
  --label rotate_0_5deg \
  --image-rotation-deg 0.5 \
  --center 400 300 \
  --normalize
```

Scored outputs:

```bash
python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json \
  --output outputs/homography/template_synthetic_drift_stability.json \
  --warn-mean-world-units 1.0 \
  --warn-max-world-units 2.0

python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json \
  --output outputs/homography/template_synthetic_drift_grid_stability.json \
  --image-width 800 \
  --image-height 600 \
  --grid-cols 5 \
  --grid-rows 4 \
  --warn-mean-world-units 1.0 \
  --warn-max-world-units 2.0
```

### Verify

Verification commands:

```bash
python3 scripts/perturb_homography.py --help
python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json \
  --output outputs/homography/template_pair_stability_check.json
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py
```

Verified evidence:

- Perturbation CLI prints expected help.
- Three perturbed homography JSON files were written.
- Source-anchor stability scoring reported nonzero drift for all perturbed variants.
- The 10 px vertical shift crossed the provisional 1.0 mean world-unit warning threshold on source anchors.
- Grid-anchor stability scoring wrote a 20-anchor stability JSON.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.

### Result

Loop 1C validates the temporal-drift measurement machinery with controlled synthetic perturbations. It still does not claim real camera calibration robustness.

### Next Loop

Loop 2 should acquire or receive real fixed-roadside footage, then run the manual homography and temporal stability workflow on actual frames.

## Loop 1D: Result Aggregation and Reproduction Workflow

Date: 2026-07-04

### Plan

- Make the existing homography and stability outputs comparable in a single table.
- Refresh repo evidence for runnable and reference calibration baselines.
- Add an operational multi-agent workflow that defines roles, handoffs, and evidence gates.
- Keep the next real-data loop ready for manual homography, stability scoring, and deep baseline reproduction.

### Implement

- Added `scripts/summarize_calibration_outputs.py`.
- Added `scripts/record_run_manifest.py`.
- Added `scripts/run_regression_checks.py`.
- Added `research/multi_agent_reproduction_workflow.md`.
- Added `research/environment.md`.
- Added `research/active_research_board.md`.
- Added `research/scene_inventory.md`.
- Added `research/repo_attempt_templates.md`.
- Added `research/run_manifests/loop_1d_aggregation_manifest.json`.
- Added `research/results/calibration_output_summary.md`.
- Added `outputs/homography/calibration_output_summary.csv`.
- Updated `research/repo_runbook.md`, `research/evidence_ledger.md`, `research/method_matrix.md`, and `research/benchmark_protocol.md`.
- Added CTRL-C and WildCamera to the tracked baseline set.
- Added result aggregation as a required gate after calibration JSON outputs are created.

### Apply

Summarized the current homography and stability JSON outputs:

```bash
python3 scripts/summarize_calibration_outputs.py \
  --inputs outputs/homography/*.json \
  --markdown research/results/calibration_output_summary.md \
  --csv outputs/homography/calibration_output_summary.csv
```

Recorded aggregation provenance:

```bash
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1d_aggregation_manifest.json \
  --command "python3 scripts/summarize_calibration_outputs.py --inputs outputs/homography/*.json --markdown research/results/calibration_output_summary.md --csv outputs/homography/calibration_output_summary.csv" \
  --exit-code 0 \
  --inputs outputs/homography/template_homography.json outputs/homography/template_pair_stability_check.json outputs/homography/template_rotate_0_5deg.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_stability.json outputs/homography/template_synthetic_drift_grid_stability.json outputs/homography/template_synthetic_drift_stability.json \
  --outputs research/results/calibration_output_summary.md outputs/homography/calibration_output_summary.csv \
  --notes "Loop 1D calibration output aggregation"
```

### Verify

Verification commands:

```bash
python3 scripts/summarize_calibration_outputs.py --help
python3 scripts/record_run_manifest.py --help
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py
```

Verified evidence:

- The summarizer CLI prints expected help.
- The manifest recorder CLI prints expected help.
- Regression checks pass for validator positive/negative cases, template homography, synthetic drift, and summarizer sections.
- The summarizer wrote `research/results/calibration_output_summary.md`.
- The summarizer wrote `outputs/homography/calibration_output_summary.csv`.
- The manifest recorder wrote `research/run_manifests/loop_1d_aggregation_manifest.json`.
- The summary includes 8 input JSON files: 4 homography results and 4 stability results.
- The Markdown summary preserves max drift and warning count fields.
- The active board, scene inventory, environment snapshot, and repo attempt template now exist.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.

### Result

Loop 1D turns scattered calibration JSON outputs into reusable comparison artifacts and formalizes the multi-agent research workflow. This improves reproducibility, but still does not replace the need for real fixed-roadside footage.

### Next Loop

Loop 2 should either:

1. Acquire real fixed-roadside footage and run the manual homography plus stability workflow.
2. If real footage is still unavailable, attempt the lightest external baseline setup on a local image fixture or approved public sample: GeoCalib first, then AnyCalib or Perspective Fields.

## Loop 1E: Embedded Output Provenance

Date: 2026-07-04

### Plan

- Address the remaining reproducibility gap from the sidecar audit: generated JSON outputs lacked embedded provenance.
- Add a shared provenance helper.
- Update output-writing scripts without changing their core metrics.
- Regenerate existing template and synthetic outputs with the new schema.
- Verify provenance through regression checks.

### Implement

- Added `scripts/provenance.py`.
- Added `research/output_provenance_contract.md`.
- Updated `scripts/compute_homography.py`.
- Updated `scripts/score_homography_stability.py`.
- Updated `scripts/perturb_homography.py`.
- Updated `scripts/summarize_calibration_outputs.py`.
- Updated `scripts/run_regression_checks.py` to assert provenance.
- Updated `research/benchmark_protocol.md` and `research/multi_agent_reproduction_workflow.md`.

### Apply

Regenerated the current template and synthetic artifacts:

```bash
python3 scripts/compute_homography.py \
  --points data/annotations/homography_points.template.json \
  --output outputs/homography/template_homography.json

python3 scripts/perturb_homography.py \
  --input outputs/homography/template_homography.json \
  --output outputs/homography/template_shift_x_5px.json \
  --label shift_x_5px \
  --image-translate 5 0 \
  --normalize

python3 scripts/perturb_homography.py \
  --input outputs/homography/template_homography.json \
  --output outputs/homography/template_shift_y_10px.json \
  --label shift_y_10px \
  --image-translate 0 10 \
  --normalize

python3 scripts/perturb_homography.py \
  --input outputs/homography/template_homography.json \
  --output outputs/homography/template_rotate_0_5deg.json \
  --label rotate_0_5deg \
  --image-rotation-deg 0.5 \
  --center 400 300 \
  --normalize

python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json \
  --output outputs/homography/template_stability.json

python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json \
  --output outputs/homography/template_pair_stability_check.json

python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json \
  --output outputs/homography/template_synthetic_drift_stability.json \
  --warn-mean-world-units 1.0 \
  --warn-max-world-units 2.0

python3 scripts/score_homography_stability.py \
  --results outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json \
  --output outputs/homography/template_synthetic_drift_grid_stability.json \
  --image-width 800 \
  --image-height 600 \
  --grid-cols 5 \
  --grid-rows 4 \
  --warn-mean-world-units 1.0 \
  --warn-max-world-units 2.0

python3 scripts/summarize_calibration_outputs.py \
  --inputs outputs/homography/*.json \
  --markdown research/results/calibration_output_summary.md \
  --csv outputs/homography/calibration_output_summary.csv
```

Recorded the regeneration manifest:

```bash
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1e_provenance_regeneration_manifest.json \
  --command "regenerated template homography, perturbations, stability outputs, and calibration summary with embedded provenance" \
  --exit-code 0 \
  --inputs data/annotations/homography_points.template.json outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json outputs/homography/template_stability.json outputs/homography/template_pair_stability_check.json outputs/homography/template_synthetic_drift_stability.json outputs/homography/template_synthetic_drift_grid_stability.json \
  --outputs research/results/calibration_output_summary.md outputs/homography/calibration_output_summary.csv \
  --notes "Loop 1E regenerated calibration artifacts with embedded provenance"
```

### Verify

Verification commands:

```bash
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py
```

Verified evidence:

- Regression checks pass and now assert provenance in homography and stability outputs.
- The Markdown summary includes a provenance section.
- Generated JSON outputs include script hash, input hashes, command argv, environment, and declared outputs.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- A scan for open-task markers and non-ASCII drift found no matches.

### Result

Loop 1E upgrades the local calibration artifacts from metric-only JSON to audit-ready JSON with embedded provenance. The work is still synthetic/template-only until real footage is provided or downloaded.

### Next Loop

Loop 2 should acquire real fixed-roadside footage or receive approval to download a public sample, then apply the now-provenanced workflow to real frames.

## Loop 1F: Data-Ingestion Contract and Scene Validation

Date: 2026-07-05

### Plan

- Make the first real-data step auditable before any calibration method is interpreted.
- Add a structured scene-card validator and template.
- Extend frame extraction so it writes a provenance-bearing JSON manifest.
- Update protocol documents so future repo and paper comparisons require scene metadata, frame manifests, and output provenance.
- Verify the ingestion path with a tiny generated video fixture.

### Implement

- Added `scripts/validate_scene_card.py`.
- Added `data/scenes/scene_card.template.json`.
- Added `data/scenes/scene_card.invalid.example.json`.
- Updated `scripts/extract_frames.py` to write `manifest.csv`, `manifest.json`, and extracted-frame hash records.
- Added overwrite protection to `scripts/extract_frames.py` so stale manifests or frames are rejected unless `--overwrite` is used.
- Updated `scripts/run_regression_checks.py` with strict scene-card, checksum, stale-output, and frame-extraction checks.
- Updated `research/scene_inventory.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/active_research_board.md`.
- Updated `research/repo_runbook.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/repo_attempt_templates.md`.
- Added `research/run_manifests/loop_1f_data_ingestion_manifest.json`.
- Updated `experiments/loop_01_manual_homography/README.md`.
- Updated `experiments/loop_02_temporal_stability/README.md`.

### Apply

Applied the new validator to the scene-card template, negative fixture, strict synthetic fixture, and checksum-mismatch fixture. Applied frame extraction to a generated tiny AVI inside the regression check to confirm that the extractor rejects stale outputs unless `--overwrite` is used and writes a JSON manifest with provenance and frame hashes.

### Verify

Verification commands:

```bash
python3 scripts/validate_scene_card.py --help
python3 scripts/validate_scene_card.py \
  --card data/scenes/scene_card.template.json
python3 scripts/validate_scene_card.py \
  --card data/scenes/scene_card.invalid.example.json
python3 scripts/run_regression_checks.py
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1f_data_ingestion_manifest.json \
  --command "python3 scripts/run_regression_checks.py" \
  --exit-code 0 \
  --inputs scripts/validate_scene_card.py scripts/extract_frames.py scripts/run_regression_checks.py scripts/provenance.py data/scenes/scene_card.template.json data/scenes/scene_card.invalid.example.json \
  --outputs /private/tmp/cats_regression/strict_scene_card.json /private/tmp/cats_regression/strict_scene_card_bad_checksum.json /private/tmp/cats_regression/frames/manifest.csv /private/tmp/cats_regression/frames/manifest.json \
  --notes "Loop 1F data-ingestion validation, strict scene-card checksum gate, stale-output extraction protection, and frame-manifest provenance"
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py
```

Verified evidence:

- Scene-card validator CLI prints expected help.
- The scene-card template passes validation.
- The invalid scene-card fixture fails validation as expected.
- A strict synthetic scene card passes with storage and matching SHA256.
- A strict checksum-mismatch scene card fails as expected.
- Regression checks create a tiny local video, verify stale extraction outputs are rejected, extract three frames with `--overwrite`, and verify `manifest.json`.
- The frame JSON manifest includes provenance and extracted-frame hashes.
- Homography, drift, and summary regression checks still pass.
- Run manifest is recorded at `research/run_manifests/loop_1f_data_ingestion_manifest.json`.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.

### Result

Loop 1F turns data ingestion into a claim gate. A real calibration result now requires a strict-validated scene card, a frame extraction manifest with provenance and frame hashes, validated annotations, generated calibration artifacts with embedded provenance, and a loop run manifest.

### Next Loop

Loop 2 should acquire real fixed-roadside footage or receive approval to download a public sample, then create `data/scenes/<scene>.json`, extract frames, compute homographies, score temporal stability, and attempt the first lightweight external baseline on the same frames.

## Loop 1G: External Source Refresh and Baseline Decision Map

Date: 2026-07-05

### Plan

- Continue the actual research goal by refreshing primary external sources.
- Verify current official repos, papers, datasets, and challenge pages.
- Convert the external source review into a practical baseline decision map.
- Update the operational research files so Loop 2 has a source-backed order of work.

### Implement

- Added `research/loop_1g_external_research_landscape.md`.
- Updated `research/evidence_ledger.md`.
- Updated `research/method_matrix.md`.
- Updated `research/repo_runbook.md`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/conference_challenge_watchlist.md`.
- Updated `research/active_research_board.md`.
- Added `research/run_manifests/loop_1g_external_research_manifest.json`.

### Apply

Reviewed and synthesized official or primary sources for GeoCalib, AnyCalib, deep_vp, TLCalib, TrafficLab-3D, BrnoCompSpeed, TUMTraf-V2X, RCooper, RESOLVE, MamV2XCalib, UniCalib, SOFI, CalibAnyView, camera-to-satellite braking analysis, mobile road-geometry calibration, and AI City Challenge 2026.

### Verify

Verification commands:

```bash
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data/annotations data/scenes camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1g_external_research_manifest.json \
  --command "external primary-source review via official repos, arXiv/OpenAccess pages, dataset pages, and AI City Challenge page" \
  --exit-code 0 \
  --inputs research/loop_1g_external_research_landscape.md research/evidence_ledger.md research/method_matrix.md research/repo_runbook.md research/dataset_access_plan.md research/conference_challenge_watchlist.md research/active_research_board.md research/loop_log.md \
  --outputs research/loop_1g_external_research_landscape.md research/evidence_ledger.md research/method_matrix.md research/repo_runbook.md research/dataset_access_plan.md research/conference_challenge_watchlist.md research/active_research_board.md research/loop_log.md \
  --notes "Loop 1G external research refresh and baseline decision map"
```

Verified evidence:

- Official/source pages were checked on 2026-07-05.
- The new landscape file records source-specific decisions and preconditions.
- Method matrix now separates immediate, timeboxed, deferred, and watch-only baselines.
- Dataset plan now distinguishes speed-benchmark, multimodal, and trend-source datasets.
- AI City 2026 watchlist now reflects the current six-track ECCV 2026 challenge page.
- Run manifest is recorded at `research/run_manifests/loop_1g_external_research_manifest.json`.

### Result

Loop 1G turns the broad external literature/repo search into an execution order: manual/provenanced geometry first, GeoCalib then AnyCalib, deep_vp for traffic-specific VP evidence, map/satellite workflows when imagery exists, and multimodal datasets only when the project selects a camera-LiDAR validation branch.

### Next Loop

Loop 2 should still acquire real fixed-roadside footage or receive approval to download a public sample. Once a scene is registered, the first empirical baseline order is manual homography, temporal stability scoring, GeoCalib, AnyCalib, then deep_vp preview on the same frames.

## Loop 1H: Downstream Trajectory Feature Sensitivity

Date: 2026-07-05

### Plan

- Connect calibration perturbations to downstream trajectory and reward-relevant features.
- Add a reusable analyzer for projected world tracks, speed, acceleration, THW, and TTC.
- Apply it to existing synthetic homography variants.
- Document why downstream feature stability is required before reward or AV-like behavior interpretation.

### Implement

- Added `scripts/analyze_trajectory_sensitivity.py`.
- Added `data/annotations/vehicle_tracks.synthetic.example.json`.
- Added `experiments/loop_04_downstream_sensitivity/README.md`.
- Added `research/results/trajectory_feature_sensitivity_analysis.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/method_matrix.md`.
- Updated `research/active_research_board.md`.
- Updated `research/repo_runbook.md`.
- Updated `research/output_provenance_contract.md`.
- Added `research/run_manifests/loop_1h_trajectory_sensitivity_manifest.json`.

### Apply

Applied the analyzer to the existing template homography and three synthetic perturbations:

```bash
python3 scripts/analyze_trajectory_sensitivity.py \
  --tracks data/annotations/vehicle_tracks.synthetic.example.json \
  --homographies outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json \
  --output outputs/trajectory_sensitivity/template_synthetic_trajectory_sensitivity.json \
  --warn-position-rmse 0.05 \
  --warn-speed-delta 0.05
```

### Verify

Verification commands:

```bash
python3 scripts/analyze_trajectory_sensitivity.py --help
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data/annotations data/scenes camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1h_trajectory_sensitivity_manifest.json \
  --command "python3 scripts/analyze_trajectory_sensitivity.py --tracks data/annotations/vehicle_tracks.synthetic.example.json --homographies outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json --output outputs/trajectory_sensitivity/template_synthetic_trajectory_sensitivity.json --warn-position-rmse 0.05 --warn-speed-delta 0.05" \
  --exit-code 0 \
  --inputs scripts/analyze_trajectory_sensitivity.py data/annotations/vehicle_tracks.synthetic.example.json outputs/homography/template_homography.json outputs/homography/template_shift_x_5px.json outputs/homography/template_shift_y_10px.json outputs/homography/template_rotate_0_5deg.json research/results/trajectory_feature_sensitivity_analysis.md experiments/loop_04_downstream_sensitivity/README.md research/benchmark_protocol.md research/method_matrix.md research/active_research_board.md research/repo_runbook.md research/output_provenance_contract.md research/loop_log.md \
  --outputs outputs/trajectory_sensitivity/template_synthetic_trajectory_sensitivity.json research/results/trajectory_feature_sensitivity_analysis.md experiments/loop_04_downstream_sensitivity/README.md research/loop_log.md \
  --notes "Loop 1H downstream trajectory feature sensitivity from synthetic homography perturbations"
```

Verified evidence:

- The analyzer CLI prints expected help.
- Regression checks now include trajectory sensitivity.
- The synthetic sensitivity output includes provenance.
- The reference homography has zero position RMSE against itself.
- The 5 px x-shift, 10 px y-shift, and 0.5 degree rotation all produce nonzero downstream position sensitivity.
- The 10 px y-shift produces 1.060390 world-units position RMSE on the synthetic tracks.
- The output includes speed, acceleration, THW, and TTC summaries.
- Run manifest is recorded at `research/run_manifests/loop_1h_trajectory_sensitivity_manifest.json`.

### Result

Loop 1H establishes the downstream utility gate. Calibration outputs should not be used for speed, braking, reward, or AV-like behavior claims until projected feature sensitivity is measured on the same scene and frame set.

### Next Loop

Loop 2 still requires real fixed-roadside footage or approval to download a public sample. Once real tracks exist, rerun the same analyzer on manual homography, GeoCalib/AnyCalib-assisted geometry, and traffic VP candidates.

## Loop 1I: Claim-Evidence Rubric and Risk Register

Date: 2026-07-05

### Plan

- Prevent professional research overclaims.
- Define what each evidence level permits the project to say.
- Tie claim gates to primary-source principles and current local artifacts.
- Add a risk register for the remaining empirical blockers.

### Implement

- Added `research/claim_evidence_rubric.md`.
- Added `research/loop_1i_claim_evidence_and_risk_register.md`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/active_research_board.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/repo_attempt_templates.md`.
- Updated `research/evidence_ledger.md`.
- Added `research/run_manifests/loop_1i_claim_evidence_manifest.json`.

### Apply

Mapped the current project state to claim levels:

| Area | Current Level |
|---|---:|
| external source research | 0 |
| local synthetic/tool scaffold | 1 |
| real scene ingestion | not achieved |
| real single-frame geometry | not achieved |
| real temporal stability | not achieved |
| learned baseline comparison | not achieved |
| metric traffic analytics | not achieved |
| AV-like behavior inference | not achieved |

### Verify

Verification commands:

```bash
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data/annotations data/scenes camera_calibration_deep_research_plan.md
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1i_claim_evidence_manifest.json \
  --command "claim-evidence rubric and risk register synthesis from current source research and local artifacts" \
  --exit-code 0 \
  --inputs research/claim_evidence_rubric.md research/loop_1i_claim_evidence_and_risk_register.md research/benchmark_protocol.md research/active_research_board.md research/multi_agent_reproduction_workflow.md research/repo_attempt_templates.md research/evidence_ledger.md research/loop_log.md \
  --outputs research/claim_evidence_rubric.md research/loop_1i_claim_evidence_and_risk_register.md research/benchmark_protocol.md research/active_research_board.md research/multi_agent_reproduction_workflow.md research/repo_attempt_templates.md research/evidence_ledger.md research/loop_log.md \
  --notes "Loop 1I claim-evidence rubric, risk register, and claim review gate"
```

Verified evidence:

- The rubric names claim levels and required proof.
- The risk register names unresolved blockers and next reductions.
- Benchmark protocol now points to the rubric as the authoritative claim gate.
- Repo attempt templates now require claim level, claim wording, next-level gaps, and forbidden wording.
- Run manifest is recorded at `research/run_manifests/loop_1i_claim_evidence_manifest.json`.

### Result

Loop 1I makes the research workspace claim-controlled. Current work remains Level 0 to Level 1 only: source inspection plus local synthetic/tool validation. Real scene ingestion and empirical calibration claims still require footage or an approved public sample.

### Next Loop

Loop 2 remains the first empirical loop: strict-register a real scene, extract frames, compute manual homography, score temporal stability, run trajectory sensitivity, and then attempt GeoCalib/AnyCalib/deep_vp on the same frames.

## Loop 1J: External Repo Attempt Validation Gate

Date: 2026-07-05

### Plan

- Convert the external repository attempt template into an executable validation gate.
- Preserve explicit source-inspection and deferred states without allowing them to support reproduction claims.
- Add fixture coverage so the validator is protected by the regression suite.
- Update the multi-agent workflow so external baselines cannot advance without a validated attempt note.

### Implement

- Added `scripts/validate_repo_attempt_note.py`.
- Added `data/repo_attempts/repo_attempt.valid.example.md`.
- Added `data/repo_attempts/repo_attempt.invalid.example.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/repo_attempt_templates.md`.
- Updated `research/repo_runbook.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/active_research_board.md`.
- Added `research/run_manifests/loop_1j_repo_attempt_validation_manifest.json`.

### Apply

The validator checks that every repo attempt note has:

- a top-level attempt title
- required claim fields
- required environment, input, command, output, metrics, and decision sections
- a fenced `bash` command block
- claim level from 0 to 8
- an `https://` repository URL
- no forbidden wording outside the `Forbidden wording` field

The validator treats blank fields and template placeholders as errors. It treats explicit `not_run`, `not_applicable`, `not_available`, and `none` values as warnings so source-inspection notes can be complete without pretending that a local run happened.

### Verify

Verification commands:

```bash
python3 scripts/validate_repo_attempt_note.py --help
python3 scripts/validate_repo_attempt_note.py --note data/repo_attempts/repo_attempt.valid.example.md
python3 scripts/validate_repo_attempt_note.py --note data/repo_attempts/repo_attempt.invalid.example.md
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1j_repo_attempt_validation_manifest.json \
  --command "repo attempt validator implementation, fixture validation, regression checks, py_compile, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/validate_repo_attempt_note.py data/repo_attempts/repo_attempt.valid.example.md data/repo_attempts/repo_attempt.invalid.example.md scripts/run_regression_checks.py research/repo_attempt_templates.md research/repo_runbook.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/loop_log.md \
  --outputs scripts/validate_repo_attempt_note.py data/repo_attempts/repo_attempt.valid.example.md data/repo_attempts/repo_attempt.invalid.example.md scripts/run_regression_checks.py research/repo_attempt_templates.md research/repo_runbook.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/loop_log.md \
  --notes "Loop 1J external repo attempt validation gate"
```

Verified evidence:

- The validator CLI prints expected help.
- The valid fixture passes with explicit non-run warnings.
- The invalid fixture fails with structural, placeholder, command-block, claim-level, URL, and forbidden-wording errors.
- Regression checks now include the repo attempt validator.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1j_repo_attempt_validation_manifest.json`.

### Result

Loop 1J makes external repository reproduction auditable before any heavy dependency setup. A repo can remain source-inspected with explicit non-run warnings, but it cannot be called locally attempted or reproduced unless the attempt note passes the validator and, for output claims, passes `--require-output`.

### Next Loop

Loop 2 remains blocked on real fixed-roadside footage or approval to download an approved public sample. Once a scene is registered, create a strict scene card, extract frames with hashes, compute manual homography, run stability and trajectory sensitivity, then validate GeoCalib/AnyCalib/deep_vp attempt notes on the same frame set.

## Loop 1K: Validated Source-Inspection Notes for Top Baselines

Date: 2026-07-05

### Plan

- Apply the Loop 1J repo-attempt validator to the first external baselines.
- Re-check primary source pages for GeoCalib, AnyCalib, and deep_vp.
- Create Level 0 source-inspection notes that are useful for handoff but impossible to confuse with local reproduction evidence.
- Update the active board and evidence ledger with the validated notes.

### Implement

- Added `research/results/geocalib_attempt_20260705.md`.
- Added `research/results/anycalib_attempt_20260705.md`.
- Added `research/results/deep_vp_attempt_20260705.md`.
- Added `research/loop_1k_source_inspection_attempts.md`.
- Updated `research/repo_runbook.md`.
- Updated `research/active_research_board.md`.
- Updated `research/evidence_ledger.md`.
- Added `research/run_manifests/loop_1k_source_inspection_attempts_manifest.json`.

### Apply

Primary sources checked:

| Method | Sources Checked | Source-Level Decision |
|---|---|---|
| GeoCalib | https://github.com/cvg/GeoCalib, https://arxiv.org/abs/2409.06704 | keep as first modern intrinsics plus gravity baseline |
| AnyCalib | https://github.com/javrtg/AnyCalib, https://arxiv.org/abs/2503.12701 | keep as second intrinsic/distortion baseline on the same frames |
| deep_vp | https://github.com/kocurvik/deep_vp, https://arxiv.org/abs/2103.11438 | keep as first traffic-specific vehicle-VP baseline |

All three attempt notes are Claim Level 0. They permit source-inspection wording only. They explicitly forbid local reproduction wording until a clone, commit hash, environment, checkpoint hash, input frame manifest, command transcript, output artifact, and metrics exist.

### Verify

Verification commands:

```bash
python3 scripts/validate_repo_attempt_note.py --note research/results/geocalib_attempt_20260705.md
python3 scripts/validate_repo_attempt_note.py --note research/results/anycalib_attempt_20260705.md
python3 scripts/validate_repo_attempt_note.py --note research/results/deep_vp_attempt_20260705.md
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1k_source_inspection_attempts_manifest.json \
  --command "validated GeoCalib, AnyCalib, and deep_vp Level 0 source-inspection attempt notes after primary source review" \
  --exit-code 0 \
  --inputs research/results/geocalib_attempt_20260705.md research/results/anycalib_attempt_20260705.md research/results/deep_vp_attempt_20260705.md research/loop_1k_source_inspection_attempts.md research/repo_runbook.md research/active_research_board.md research/evidence_ledger.md research/loop_log.md scripts/validate_repo_attempt_note.py \
  --outputs research/results/geocalib_attempt_20260705.md research/results/anycalib_attempt_20260705.md research/results/deep_vp_attempt_20260705.md research/loop_1k_source_inspection_attempts.md research/repo_runbook.md research/active_research_board.md research/evidence_ledger.md research/loop_log.md \
  --notes "Loop 1K validated source-inspection notes for first external baselines"
```

Verified evidence:

- GeoCalib, AnyCalib, and deep_vp attempt notes pass the validator.
- Validator warnings are intentional Level 0 non-run states.
- Regression checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1k_source_inspection_attempts_manifest.json`.

### Result

Loop 1K turns the top external baseline queue into validated, auditable Level 0 attempt notes. The research workspace can now hand off GeoCalib, AnyCalib, and deep_vp setup without ambiguity about what has and has not been run.

### Next Loop

The empirical blocker remains unchanged: acquire real fixed-roadside footage or approve a public fixed-roadside sample. If data is still unavailable, the next non-data loop should prepare command-wrapper templates for GeoCalib, AnyCalib, and deep_vp that write outputs into the project provenance contract.

## Loop 1L: External Baseline Run-Planning Contract

Date: 2026-07-05

### Plan

- Prepare concrete run-plan and dry-run machinery for GeoCalib, AnyCalib, and deep_vp.
- Keep the method state claim-controlled: planning and dry-run outputs must not be confused with reproduction evidence.
- Add regression coverage using concrete local scene/frame fixtures.
- Document how future external runs must be planned, executed, manifested, and validated.

### Implement

- Added `data/external_baselines/first_wave_baselines.json`.
- Added `scripts/plan_external_baseline_run.py`.
- Added `scripts/run_external_baseline.py`.
- Added `research/external_baseline_execution_contract.md`.
- Added `research/loop_1l_external_baseline_run_planning.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/repo_runbook.md`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/method_matrix.md`.
- Updated `research/active_research_board.md`.
- Updated `research/evidence_ledger.md`.
- Added `research/run_manifests/loop_1l_external_baseline_run_planning_manifest.json`.

### Apply

The new planner takes a strict scene card and frame manifest, then writes:

- method-specific JSON plan with embedded provenance
- optional Markdown plan
- `outputs/<method>/<scene>/frame_list.txt`
- setup, run, manifest, and repo-attempt validation commands
- expected output paths and claim boundaries

The new runner supports dry-run mode for input/provenance checking before dependency setup. It also defines a controlled entry point for later GeoCalib, AnyCalib, and deep_vp execution once dependencies, repo commits, checkpoints, and real frames exist.

### Verify

Verification commands:

```bash
python3 scripts/plan_external_baseline_run.py --help
python3 scripts/run_external_baseline.py --help
python3 scripts/plan_external_baseline_run.py \
  --method bad \
  --scene-card data/scenes/scene_card.template.json \
  --frame-manifest data/scenes/scene_card.template.json \
  --plan-json /private/tmp/unused_external_plan.json
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/plan_external_baseline_run.py scripts/run_external_baseline.py
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1l_external_baseline_run_planning_manifest.json \
  --command "external baseline run-plan configuration, planner, dry-run runner, regression fixtures, and documentation" \
  --exit-code 0 \
  --inputs data/external_baselines/first_wave_baselines.json scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/run_regression_checks.py research/external_baseline_execution_contract.md research/loop_1l_external_baseline_run_planning.md research/output_provenance_contract.md research/repo_runbook.md research/benchmark_protocol.md research/multi_agent_reproduction_workflow.md research/method_matrix.md research/active_research_board.md research/evidence_ledger.md research/loop_log.md \
  --outputs data/external_baselines/first_wave_baselines.json scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/run_regression_checks.py research/external_baseline_execution_contract.md research/loop_1l_external_baseline_run_planning.md research/output_provenance_contract.md research/repo_runbook.md research/benchmark_protocol.md research/multi_agent_reproduction_workflow.md research/method_matrix.md research/active_research_board.md research/evidence_ledger.md research/loop_log.md \
  --notes "Loop 1L external baseline run-planning contract and dry-run path"
```

Verified evidence:

- Planner and runner CLIs print expected help.
- Unknown method fails with a clear available-method list.
- Regression checks generate plans for GeoCalib, AnyCalib, and deep_vp from concrete local fixtures.
- Regression checks verify run-plan provenance, generated frame lists, Markdown titles, and dry-run JSON provenance.
- Existing homography, scene-card, repo-attempt, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1l_external_baseline_run_planning_manifest.json`.

### Result

Loop 1L makes first-wave external baseline execution reproducible before dependency setup. GeoCalib, AnyCalib, and deep_vp now have source notes, run-plan contracts, dry-run input/provenance checks, and claim boundaries. They remain not attempted until an output-producing command is run on a strict-registered scene and the attempt note passes validation.

### Next Loop

The empirical blocker remains real fixed-roadside footage or an approved public sample. If still unavailable, the next non-data loop should add real-scene readiness checklists for annotation, visual inspection, and mentor handoff so the first scene can move quickly from video receipt to baseline comparison.

## Loop 1M: Scene Readiness Intake Report

Date: 2026-07-05

### Plan

- Add a consolidated readiness report for the first real or approved public fixed-roadside scene.
- Audit scene card, frame manifest, optional annotations, optional outputs, tracks, trajectory sensitivity, and external baseline planning readiness.
- Keep the report claim-controlled so annotations do not become geometry claims and dry-run/planning artifacts do not become reproduction claims.
- Add regression coverage using concrete local fixtures.

### Implement

- Added `scripts/build_scene_readiness_report.py`.
- Added `research/scene_readiness_contract.md`.
- Added `research/loop_1m_scene_readiness_intake.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/active_research_board.md`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/method_matrix.md`.
- Updated `research/evidence_ledger.md`.
- Added `research/run_manifests/loop_1m_scene_readiness_intake_manifest.json`.

### Apply

The new readiness report writes:

- lane-level readiness status
- maximum current claim level
- missing artifacts for the next claim level
- recommended next commands
- input file records
- embedded provenance
- optional Markdown summary for mentor handoff

It checks these lanes:

- scene registration
- frame ingestion
- homography annotation
- single-frame geometry
- temporal stability
- track annotation
- trajectory sensitivity
- external baseline planning

### Verify

Verification commands:

```bash
python3 scripts/build_scene_readiness_report.py --help
python3 scripts/build_scene_readiness_report.py \
  --scene-card data/scenes/scene_card.template.json \
  --output-json /private/tmp/readiness_bad.json \
  --external-methods bad
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1m_scene_readiness_intake_manifest.json \
  --command "scene readiness report generator, regression fixture, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_scene_readiness_report.py scripts/run_regression_checks.py research/scene_readiness_contract.md research/loop_1m_scene_readiness_intake.md research/active_research_board.md research/dataset_access_plan.md research/benchmark_protocol.md research/multi_agent_reproduction_workflow.md research/output_provenance_contract.md research/method_matrix.md research/evidence_ledger.md research/loop_log.md \
  --outputs scripts/build_scene_readiness_report.py scripts/run_regression_checks.py research/scene_readiness_contract.md research/loop_1m_scene_readiness_intake.md research/active_research_board.md research/dataset_access_plan.md research/benchmark_protocol.md research/multi_agent_reproduction_workflow.md research/output_provenance_contract.md research/method_matrix.md research/evidence_ledger.md research/loop_log.md \
  --notes "Loop 1M scene readiness intake report"
```

Verified evidence:

- Readiness report CLI prints expected help.
- Unknown external methods fail fast.
- Regression checks create strict scene-card, frame-manifest, and homography-annotation fixtures.
- Regression checks verify scene registration, frame ingestion, and homography annotation lanes are ready.
- Regression checks verify single-frame geometry remains blocked until a homography output exists.
- Regression checks verify the claim ceiling remains Level 2 for scene ingestion plus annotation readiness.
- Regression checks verify Markdown report generation.
- Existing homography, scene-card, repo-attempt, external baseline planning, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1m_scene_readiness_intake_manifest.json`.

### Result

Loop 1M gives the first empirical scene a consolidated intake gate. A real scene can now move from receipt to strict scene card, frame extraction, readiness report, manual geometry, temporal stability, external baseline planning, and downstream sensitivity with clear claim ceilings at each step.

### Next Loop

The main empirical blocker remains unchanged: acquire real fixed-roadside footage or approve a public fixed-roadside sample. If data is still unavailable, the next useful non-data loop is to add a visual-review note template for BEV overlays, horizon/gravity plausibility, and failure-mode signoff.

## Loop 1N: Visual Review Gate

Date: 2026-07-05

### Plan

- Convert informal BEV/overlay inspection into a validated evidence artifact.
- Add a visual-review note validator with passing and failing fixtures.
- Require visual-review signoff before mentor-facing geometry claims.
- Keep visual review as companion evidence, not a substitute for metrics or provenance.

### Implement

- Added `scripts/validate_visual_review_note.py`.
- Added `data/visual_reviews/visual_review.valid.example.md`.
- Added `data/visual_reviews/visual_review.invalid.example.md`.
- Added `research/visual_review_contract.md`.
- Added `research/loop_1n_visual_review_gate.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/scene_readiness_contract.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/method_matrix.md`.
- Updated `research/active_research_board.md`.
- Updated `research/claim_evidence_rubric.md`.
- Updated `research/evidence_ledger.md`.
- Added `research/run_manifests/loop_1n_visual_review_gate_manifest.json`.

### Apply

The validator checks:

- top-level visual-review title
- required claim fields
- `## Inputs`
- `## Geometry Review`
- `## Traffic Review`
- `## Quantitative Cross-Checks`
- `## Decision`
- claim level from 0 to 8
- decision value as accept, revise, or reject
- affirmative reviewer signoff
- forbidden wording
- optional artifact path existence with `--require-artifacts`

### Verify

Verification commands:

```bash
python3 scripts/validate_visual_review_note.py --help
python3 scripts/validate_visual_review_note.py --note data/visual_reviews/visual_review.valid.example.md
python3 scripts/validate_visual_review_note.py --note data/visual_reviews/visual_review.valid.example.md --require-artifacts
python3 scripts/validate_visual_review_note.py --note data/visual_reviews/visual_review.invalid.example.md
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1n_visual_review_gate_manifest.json \
  --command "visual review validator, fixtures, workflow documentation, regression, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/validate_visual_review_note.py data/visual_reviews/visual_review.valid.example.md data/visual_reviews/visual_review.invalid.example.md scripts/run_regression_checks.py research/visual_review_contract.md research/loop_1n_visual_review_gate.md research/benchmark_protocol.md research/scene_readiness_contract.md research/multi_agent_reproduction_workflow.md research/output_provenance_contract.md research/method_matrix.md research/active_research_board.md research/claim_evidence_rubric.md research/evidence_ledger.md research/loop_log.md \
  --outputs scripts/validate_visual_review_note.py data/visual_reviews/visual_review.valid.example.md data/visual_reviews/visual_review.invalid.example.md scripts/run_regression_checks.py research/visual_review_contract.md research/loop_1n_visual_review_gate.md research/benchmark_protocol.md research/scene_readiness_contract.md research/multi_agent_reproduction_workflow.md research/output_provenance_contract.md research/method_matrix.md research/active_research_board.md research/claim_evidence_rubric.md research/evidence_ledger.md research/loop_log.md \
  --notes "Loop 1N visual review gate"
```

Verified evidence:

- Visual-review validator CLI prints expected help.
- Valid fixture passes with explicit unavailable/not-reviewed warnings.
- Valid fixture passes with `--require-artifacts`.
- Invalid fixture fails with structural, placeholder, claim-level, decision, signoff, and forbidden-wording errors.
- Regression checks now include visual-review validation.
- Existing homography, scene-card, repo-attempt, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1n_visual_review_gate_manifest.json`.

### Result

Loop 1N adds an auditable visual-review gate. Geometry results now require structured inspection of BEV/overlay plausibility, horizon/gravity plausibility, near/far-field behavior, traffic-cue alignment, quantitative cross-checks, failure modes, and reviewer signoff before mentor-facing geometry claims.

### Next Loop

The empirical blocker remains real fixed-roadside footage or an approved public sample. If data is still unavailable, the next useful non-data loop is to add a per-scene mentor handoff packet generator that bundles scene card, readiness report, visual review, run manifests, outputs, and next actions.

## Loop 1O: Mentor Handoff Packet

Date: 2026-07-05

### Plan

- Add a generated per-scene handoff packet for mentor-facing review.
- Bundle scene card, frame manifest, readiness report, visual review, outputs, run plans, repo notes, manifests, result summaries, and governance docs.
- Import claim ceiling from the readiness report instead of inventing a new claim.
- Add regression coverage for complete and partial packet states.

### Implement

- Added `scripts/build_handoff_packet.py`.
- Added `research/handoff_packet_contract.md`.
- Added `research/loop_1o_mentor_handoff_packet.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/scene_readiness_contract.md`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/method_matrix.md`.
- Updated `research/active_research_board.md`.
- Updated `research/evidence_ledger.md`.
- Added `research/run_manifests/loop_1o_mentor_handoff_packet_manifest.json`.

### Apply

The handoff packet writes:

- artifact index grouped by evidence type
- file existence, size, and SHA256 records
- readiness claim ceiling
- visual-review decision summary
- packet status
- missing core artifacts
- recommended next actions
- embedded provenance

### Verify

Verification commands:

```bash
python3 scripts/build_handoff_packet.py --help
python3 scripts/build_handoff_packet.py \
  --scene-id smoke_scene \
  --output-json /private/tmp/smoke_handoff.json \
  --output-md /private/tmp/smoke_handoff.md
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1o_mentor_handoff_packet_manifest.json \
  --command "handoff packet generator, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_handoff_packet.py scripts/run_regression_checks.py research/handoff_packet_contract.md research/loop_1o_mentor_handoff_packet.md research/scene_readiness_contract.md research/benchmark_protocol.md research/multi_agent_reproduction_workflow.md research/output_provenance_contract.md research/method_matrix.md research/active_research_board.md research/evidence_ledger.md research/loop_log.md \
  --outputs scripts/build_handoff_packet.py scripts/run_regression_checks.py research/handoff_packet_contract.md research/loop_1o_mentor_handoff_packet.md research/scene_readiness_contract.md research/benchmark_protocol.md research/multi_agent_reproduction_workflow.md research/output_provenance_contract.md research/method_matrix.md research/active_research_board.md research/evidence_ledger.md research/loop_log.md \
  --notes "Loop 1O mentor handoff packet"
```

Verified evidence:

- Handoff packet CLI prints expected help.
- Smoke packet writes JSON and Markdown while reporting missing core artifacts.
- Regression checks create a complete fixture packet and partial fixture packet.
- Complete fixture packet reports `ready_for_review`.
- Readiness claim level is imported into the packet.
- Visual-review decision is summarized.
- Run manifest count is recorded.
- Markdown packet includes the expected title.
- Partial packet reports missing core artifacts.
- Existing homography, scene-card, repo-attempt, visual review, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1o_mentor_handoff_packet_manifest.json`.

### Result

Loop 1O creates the mentor-facing review surface for future scenes. Once real footage exists, the team can generate a packet that shows every artifact, its hash, the current claim ceiling, the visual-review decision, missing blockers, and next actions in one place.

### Next Loop

The empirical blocker remains real fixed-roadside footage or an approved public sample. If data is still unavailable, the next useful non-data loop is to add a dataset/public-sample intake decision memo that compares candidate public fixed-roadside sources against license, calibration, speed, and privacy needs.

## Loop 1P: Public Sample Intake Decision

Date: 2026-07-05

### Plan

- Verify public fixed-roadside and roadside-adjacent candidate sources from official repositories, project pages, or primary paper pages.
- Create a structured candidate registry that records fixed-video fit, calibration/geometry, metric scale, speed evidence, tracks/boxes, access friction, storage risk, license status, and privacy risk.
- Add a scoring script that produces ranked JSON and Markdown outputs with provenance.
- Add regression coverage for valid and invalid candidate registries.
- Update dataset, board, inventory, evidence, and challenge watchlist documents with the decision.

### Implement

- Added `data/public_samples/public_sample_candidates.json`.
- Added `scripts/score_public_sample_candidates.py`.
- Added generated outputs:
  - `research/results/public_sample_intake_scores_20260705.json`
  - `research/results/public_sample_intake_decision_20260705.md`
- Added `research/loop_1p_public_sample_intake_decision.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/active_research_board.md`.
- Updated `research/evidence_ledger.md`.
- Updated `research/scene_inventory.md`.
- Updated `research/conference_challenge_watchlist.md`.

### Apply

The scoring registry ranks RoundaboutHD as the first public fallback after license/redistribution review. Lab footage remains priority 0 if it becomes available with access terms and scene-card metadata. BrnoCompSpeed remains the strongest later speed/calibration benchmark, Interstate-24 3D remains a later trajectory benchmark, and TUMTraf-V2X/RCooper remain multimodal branch candidates.

### Verify

Verification commands:

```bash
python3 scripts/score_public_sample_candidates.py --help
python3 scripts/score_public_sample_candidates.py \
  --candidates data/public_samples/public_sample_candidates.json \
  --output-json research/results/public_sample_intake_scores_20260705.json \
  --output-md research/results/public_sample_intake_decision_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1p_public_sample_intake_manifest.json \
  --command "public sample candidate registry, scorer, generated intake decision, regression, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs data/public_samples/public_sample_candidates.json scripts/score_public_sample_candidates.py scripts/run_regression_checks.py research/results/public_sample_intake_scores_20260705.json research/results/public_sample_intake_decision_20260705.md research/loop_1p_public_sample_intake_decision.md research/dataset_access_plan.md research/active_research_board.md research/evidence_ledger.md research/scene_inventory.md research/conference_challenge_watchlist.md research/loop_log.md \
  --outputs data/public_samples/public_sample_candidates.json scripts/score_public_sample_candidates.py scripts/run_regression_checks.py research/results/public_sample_intake_scores_20260705.json research/results/public_sample_intake_decision_20260705.md research/loop_1p_public_sample_intake_decision.md research/dataset_access_plan.md research/active_research_board.md research/evidence_ledger.md research/scene_inventory.md research/conference_challenge_watchlist.md research/loop_log.md \
  --notes "Loop 1P public sample intake decision"
```

Verified evidence:

- Public-sample scorer CLI prints expected help.
- Candidate registry produces ranked JSON and Markdown outputs.
- RoundaboutHD ranks first public fallback with an explicit license-review blocker.
- Invalid registry fixture fails under regression.
- Existing homography, scene-card, repo-attempt, visual review, handoff, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1p_public_sample_intake_manifest.json`.

### Result

Loop 1P converts the dataset blocker into an actionable intake gate. The next empirical move is no longer vague public-video searching: either approve lab footage, or approve RoundaboutHD as the first public fallback, then create a strict scene card and frame manifest before any calibration claims.

### Next Loop

Loop 2A should register the first real scene. Entry condition is either lab footage approval or RoundaboutHD license/access approval. Required outputs are a strict scene card, frame extraction manifest, readiness report, and handoff packet.

## Loop 1Q: Public Access Review Gate

Date: 2026-07-05

### Plan

- Inspect the selected public fallback, RoundaboutHD, against primary source pages.
- Add a structured access/license/privacy/storage review note before public data download or scene-card registration.
- Add a validator with normal structural validation and strict `--require-approved` mode.
- Add valid/invalid fixtures and regression coverage.
- Update dataset access, workflow, inventory, board, evidence ledger, and top-level plan documents.

### Implement

- Added `scripts/validate_access_review_note.py`.
- Added `data/access_reviews/access_review.valid.example.md`.
- Added `data/access_reviews/access_review.invalid.example.md`.
- Added `research/results/roundabouthd_access_review_20260705.md`.
- Added `research/access_review_contract.md`.
- Added `research/loop_1q_public_access_review_gate.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/scene_inventory.md`.
- Updated `research/active_research_board.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

RoundaboutHD access status is now `conditional`, not approved.

Source evidence establishes:

- official GitHub repository and README
- official Bath archive record
- dataset DOI
- archive version 1
- 8GB archive file entry
- arXiv paper page
- documented camera modeling/geometry files
- documented tracking and detection annotations

Remaining blockers:

- license interpretation for traffic-video reuse
- redistribution policy
- screenshot and derived-overlay policy
- privacy review for public-road imagery
- storage path outside git
- retention or deletion plan
- mentor or data-steward signoff

### Verify

Verification commands:

```bash
python3 scripts/validate_access_review_note.py --help
python3 scripts/validate_access_review_note.py \
  --note data/access_reviews/access_review.valid.example.md
python3 scripts/validate_access_review_note.py \
  --note data/access_reviews/access_review.valid.example.md \
  --require-approved
python3 scripts/validate_access_review_note.py \
  --note data/access_reviews/access_review.invalid.example.md
python3 scripts/validate_access_review_note.py \
  --note research/results/roundabouthd_access_review_20260705.md
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1q_public_access_review_manifest.json \
  --command "public access review validator, RoundaboutHD access review, workflow documentation, regression, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/validate_access_review_note.py data/access_reviews/access_review.valid.example.md data/access_reviews/access_review.invalid.example.md research/results/roundabouthd_access_review_20260705.md research/access_review_contract.md research/loop_1q_public_access_review_gate.md scripts/run_regression_checks.py research/dataset_access_plan.md research/multi_agent_reproduction_workflow.md research/scene_inventory.md research/active_research_board.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/validate_access_review_note.py data/access_reviews/access_review.valid.example.md data/access_reviews/access_review.invalid.example.md research/results/roundabouthd_access_review_20260705.md research/access_review_contract.md research/loop_1q_public_access_review_gate.md scripts/run_regression_checks.py research/dataset_access_plan.md research/multi_agent_reproduction_workflow.md research/scene_inventory.md research/active_research_board.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1Q public access review gate"
```

Verified evidence:

- Access-review validator CLI prints expected help.
- Valid fixture passes structural validation.
- Valid conditional fixture fails `--require-approved`.
- Invalid fixture fails with structural, placeholder, URL, claim-level, decision, signoff, and forbidden-wording errors.
- RoundaboutHD access review passes structural validation and remains conditional.
- Regression checks include the access-review gate.
- Existing homography, scene-card, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1q_public_access_review_manifest.json`.

### Result

Loop 1Q prevents the selected public fallback from being treated as approved merely because it is public. The next empirical loop must start by passing `scripts/validate_access_review_note.py --require-approved` for lab footage or RoundaboutHD, then creating a strict scene card.

### Next Loop

Loop 2A remains the first real scene registration and readiness packet. Entry condition is now stricter: an approved lab-data note or public access review that passes `--require-approved`.

## Loop 1R: Scene Intake Bundle Gate

Date: 2026-07-05

### Plan

- Add a single executable gate for the complete first-scene intake package.
- Require approved access review, strict scene card, frame manifest provenance, readiness report consistency, and optional handoff readiness.
- Add regression coverage for a synthetic approved bundle.
- Add regression coverage proving that the current conditional RoundaboutHD access review blocks a bundle.
- Update workflow, dataset, board, scene inventory, evidence ledger, and top-level plan documents.

### Implement

- Added `scripts/validate_scene_intake_bundle.py`.
- Added `research/scene_intake_bundle_contract.md`.
- Added `research/loop_1r_scene_intake_bundle_gate.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/scene_inventory.md`.
- Updated `research/active_research_board.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

The bundle validator checks:

- access review passes `scripts/validate_access_review_note.py --require-approved`
- scene card passes `scripts/validate_scene_card.py --require-storage --strict`
- frame manifest has positive frame count, provenance, existing frame files, and matching SHA256 values
- readiness report scene ID matches the expected scene ID
- readiness report includes provenance, status, lanes, and claim ceiling
- handoff packet is `ready_for_review` when `--require-handoff` is used

### Verify

Verification commands:

```bash
python3 scripts/validate_scene_intake_bundle.py --help
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1r_scene_intake_bundle_manifest.json \
  --command "scene intake bundle validator, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/validate_scene_intake_bundle.py scripts/run_regression_checks.py research/scene_intake_bundle_contract.md research/loop_1r_scene_intake_bundle_gate.md research/dataset_access_plan.md research/multi_agent_reproduction_workflow.md research/scene_inventory.md research/active_research_board.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/validate_scene_intake_bundle.py scripts/run_regression_checks.py research/scene_intake_bundle_contract.md research/loop_1r_scene_intake_bundle_gate.md research/dataset_access_plan.md research/multi_agent_reproduction_workflow.md research/scene_inventory.md research/active_research_board.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1R scene intake bundle gate"
```

Verified evidence:

- Scene-intake bundle CLI prints expected help.
- Regression builds a complete synthetic approved bundle and validates it as `ready_for_mentor_review`.
- Regression validates that the current conditional RoundaboutHD access review blocks a bundle.
- Existing homography, scene-card, access-review, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1r_scene_intake_bundle_manifest.json`.

### Result

Loop 1R gives Loop 2A a concrete exit gate. Future real-scene ingestion must now prove the complete chain: approved access, strict scene card, frame provenance, readiness report, handoff packet, and bundle report.

### Next Loop

Loop 2A still requires external approval before real data ingestion. If approval is still unavailable, the next non-data loop should prepare a mentor approval request packet that summarizes the exact RoundaboutHD blockers and the required yes/no decisions.

## Loop 1S: Access Approval Request Packet

Date: 2026-07-05

### Plan

- Refresh RoundaboutHD primary-source facts from official GitHub, Bath archive, arXiv, and Bath license protocol pages.
- Build a generator that turns a conditional access review into a mentor/data-steward approval request.
- Generate the actual RoundaboutHD approval request JSON and Markdown.
- Add regression coverage for conditional and approved access-review states.
- Update access, workflow, board, inventory, evidence, and loop documents.

### Implement

- Added `scripts/build_access_approval_request.py`.
- Added `research/access_approval_request_contract.md`.
- Added `research/loop_1s_access_approval_request_packet.md`.
- Generated:
  - `research/results/roundabouthd_approval_request_20260705.json`
  - `research/results/roundabouthd_approval_request_20260705.md`
- Updated `scripts/run_regression_checks.py`.
- Updated `research/access_review_contract.md`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/active_research_board.md`.
- Updated `research/scene_inventory.md`.
- Updated `research/evidence_ledger.md`.

### Apply

RoundaboutHD approval request status: `needs_decision`.

The packet asks for explicit decisions about:

- download approval
- scene-card registration
- frame extraction
- screenshot, overlay, BEV, and visual-report sharing
- raw and derived data redistribution
- license scope across videos, labels, code, and derived outputs
- privacy controls for public-road imagery
- storage path, retention period, and deletion plan
- citation text

### Verify

Verification commands:

```bash
python3 scripts/build_access_approval_request.py --help
python3 scripts/build_access_approval_request.py \
  --access-review research/results/roundabouthd_access_review_20260705.md \
  --candidate-scores research/results/public_sample_intake_scores_20260705.json \
  --output-json research/results/roundabouthd_approval_request_20260705.json \
  --output-md research/results/roundabouthd_approval_request_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1s_access_approval_request_manifest.json \
  --command "access approval request generator, RoundaboutHD request packet, workflow documentation, regression, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_access_approval_request.py scripts/run_regression_checks.py research/results/roundabouthd_access_review_20260705.md research/results/public_sample_intake_scores_20260705.json research/results/roundabouthd_approval_request_20260705.json research/results/roundabouthd_approval_request_20260705.md research/access_approval_request_contract.md research/loop_1s_access_approval_request_packet.md research/access_review_contract.md research/dataset_access_plan.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md research/loop_log.md \
  --outputs scripts/build_access_approval_request.py scripts/run_regression_checks.py research/results/roundabouthd_approval_request_20260705.json research/results/roundabouthd_approval_request_20260705.md research/access_approval_request_contract.md research/loop_1s_access_approval_request_packet.md research/access_review_contract.md research/dataset_access_plan.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md research/loop_log.md \
  --notes "Loop 1S access approval request packet"
```

Verified evidence:

- Approval request generator CLI prints expected help.
- RoundaboutHD approval request is generated with status `needs_decision`.
- Packet includes at least nine approval decisions.
- Regression proves a synthetic approved access review yields `approved_for_ingestion`.
- Regression proves the RoundaboutHD packet remains `needs_decision`.
- Existing homography, scene-card, access-review, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1s_access_approval_request_manifest.json`.

### Result

Loop 1S creates the exact approval packet needed to unblock RoundaboutHD safely. It does not approve the dataset; it creates the professional decision surface for the mentor or data steward.

### Next Loop

Loop 2A still requires a real approval response. If approval remains unavailable, the next non-data loop should add a post-approval scene-card generator template that consumes an approved access review and creates a first-pass scene card draft without downloading data.

## Loop 1T: Scene Card Generation Gate

Date: 2026-07-05

### Plan

- Add a generator that consumes an approved access review and writes a canonical scene-card JSON.
- Refuse conditional access reviews by default.
- Support strict-ready generation when an approved source file exists.
- Support draft generation when access is approved but storage/checksum are still pending.
- Add regression coverage for strict-ready, draft, and blocked conditional paths.
- Update workflow, dataset, board, inventory, evidence, and top-level plan documents.

### Implement

- Added `scripts/build_scene_card_from_access_review.py`.
- Added `research/scene_card_generation_contract.md`.
- Added `research/loop_1t_scene_card_generation_gate.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/active_research_board.md`.
- Updated `research/scene_inventory.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

The generator maps approved access-review fields into:

- owner/source
- access status
- license terms and citation
- privacy status
- allowed output scope
- storage path and checksum
- canonical scene-card fields required by `scripts/validate_scene_card.py`

It computes SHA256 automatically when `--storage-path` is a file. It refuses the current RoundaboutHD access review because that review is conditional.

### Verify

Verification commands:

```bash
python3 scripts/build_scene_card_from_access_review.py --help
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1t_scene_card_generation_manifest.json \
  --command "scene card generation from approved access review, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_scene_card_from_access_review.py scripts/run_regression_checks.py research/scene_card_generation_contract.md research/loop_1t_scene_card_generation_gate.md research/multi_agent_reproduction_workflow.md research/dataset_access_plan.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/build_scene_card_from_access_review.py scripts/run_regression_checks.py research/scene_card_generation_contract.md research/loop_1t_scene_card_generation_gate.md research/multi_agent_reproduction_workflow.md research/dataset_access_plan.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1T scene card generation gate"
```

Verified evidence:

- Scene-card generator CLI prints expected help.
- Regression generates a strict-ready scene card from a synthetic approved access review and source file.
- Generated strict-ready scene card passes `scripts/validate_scene_card.py --require-storage --strict`.
- Regression generates a draft card from approved access without storage and marks it `draft_pending_storage`.
- Regression confirms the current conditional RoundaboutHD access review is rejected by the generator.
- Existing homography, scene-card, access-review, approval-request, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1t_scene_card_generation_manifest.json`.

### Result

Loop 1T completes the controlled handoff from approved access review to scene-card registration. The team can now generate a strict-ready scene card after approval without manual field drift.

### Next Loop

Loop 2A still requires a real approval response and source storage. If approval remains unavailable, the next non-data loop should add a command-sequence generator for the full post-approval path from approved access review through scene card, frame extraction, readiness report, handoff packet, and bundle validation.

## Loop 1U: Post-Approval Scene Workflow Planner

Date: 2026-07-05

### Plan

- Add a planner that writes the full command sequence after access approval and source storage.
- Require `scripts/validate_access_review_note.py --require-approved` before enabling scene work.
- Require the source storage path to exist as a file before enabling frame extraction.
- Emit ordered commands, expected outputs, claim gates, blocked reasons, and provenance.
- Regression-test approved synthetic and blocked RoundaboutHD paths.
- Update workflow, dataset, board, inventory, evidence, provenance, method, and top-level plan docs.

### Implement

- Added `scripts/plan_post_approval_scene_workflow.py`.
- Added `research/post_approval_scene_workflow_contract.md`.
- Added `research/loop_1u_post_approval_scene_workflow.md`.
- Generated `research/results/roundabouthd_post_approval_workflow_plan_20260705.json`.
- Generated `research/results/roundabouthd_post_approval_workflow_plan_20260705.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/dataset_access_plan.md`.
- Updated `research/active_research_board.md`.
- Updated `research/scene_inventory.md`.
- Updated `research/evidence_ledger.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/method_matrix.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

The planner writes these post-approval steps:

- validate access review with `--require-approved`
- generate scene card from access review and source path
- validate scene card with `--require-storage --strict`
- extract frames and write frame manifests
- build scene readiness report
- build handoff packet
- validate the scene-intake bundle with `--require-handoff`
- record execution manifest after successful execution

The current RoundaboutHD access review remains conditional. The planner therefore produces `blocked_access_review` for RoundaboutHD and disables all scene-ingestion steps after the access validator.

Generated blocked plan:

- `research/results/roundabouthd_post_approval_workflow_plan_20260705.md`
- status: `blocked_access_review`
- only enabled command: `01_validate_access_review`

### Verify

Verification commands:

```bash
python3 scripts/plan_post_approval_scene_workflow.py --help
# Expected exit: 1, because the current RoundaboutHD review is conditional.
python3 scripts/plan_post_approval_scene_workflow.py \
  --access-review research/results/roundabouthd_access_review_20260705.md \
  --scene-id roundabouthd_candidate_scene \
  --storage-path data/raw_videos/roundabouthd_candidate_scene.mp4 \
  --output-json research/results/roundabouthd_post_approval_workflow_plan_20260705.json \
  --output-md research/results/roundabouthd_post_approval_workflow_plan_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1u_post_approval_scene_workflow_manifest.json \
  --command "post-approval scene workflow planner, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/plan_post_approval_scene_workflow.py scripts/run_regression_checks.py research/results/roundabouthd_access_review_20260705.md research/results/roundabouthd_post_approval_workflow_plan_20260705.json research/results/roundabouthd_post_approval_workflow_plan_20260705.md research/post_approval_scene_workflow_contract.md research/loop_1u_post_approval_scene_workflow.md research/multi_agent_reproduction_workflow.md research/dataset_access_plan.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md research/output_provenance_contract.md research/method_matrix.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/plan_post_approval_scene_workflow.py scripts/run_regression_checks.py research/results/roundabouthd_post_approval_workflow_plan_20260705.json research/results/roundabouthd_post_approval_workflow_plan_20260705.md research/post_approval_scene_workflow_contract.md research/loop_1u_post_approval_scene_workflow.md research/multi_agent_reproduction_workflow.md research/dataset_access_plan.md research/active_research_board.md research/scene_inventory.md research/evidence_ledger.md research/output_provenance_contract.md research/method_matrix.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1U post-approval scene workflow planner"
```

Verified evidence:

- Planner CLI prints expected help.
- Generated RoundaboutHD plan reports `blocked_access_review`.
- Regression generates `ready_to_execute` for a synthetic approved access review and source file.
- Regression verifies the exact command order from access validation to execution manifest.
- Regression confirms all scene-ingestion commands are enabled only in the approved path.
- Regression confirms current RoundaboutHD remains `blocked_access_review`.
- Generated workflow plans include provenance.
- Existing homography, scene-card, access-review, approval-request, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1u_post_approval_scene_workflow_manifest.json`.

### Result

Loop 1U gives Loop 2A an executable post-approval path while preserving the access gate. The project can now move from an approved source video to scene-card registration, frame provenance, readiness, handoff, bundle validation, and run manifest without manual command drift.

### Next Loop

Loop 2A should execute only after approval and source storage exist. If neither lab footage nor RoundaboutHD approval is available, continue with the mentor/data-steward decision loop and do not download public video.

## Loop 1V: External Source Evidence Index

Date: 2026-07-05

### Plan

- Refresh the primary-source-backed external research layer.
- Add a structured registry for methods, datasets, challenge reports, and conference/watchlist sources.
- Add a generator that validates the registry and writes JSON/Markdown decision reports.
- Tie every source to project use, claim boundary, preconditions, setup risk, data-access risk, evidence strength, and decision band.
- Regression-test valid and broken source registries.
- Update workflow, method, bibliography, watchlist, provenance, evidence, top-level plan, and loop docs.

### Implement

- Added `data/external_sources/calibration_source_registry.json`.
- Added `scripts/build_external_source_index.py`.
- Added `research/results/external_source_index_20260705.json`.
- Added `research/results/external_source_index_20260705.md`.
- Added `research/loop_1v_external_source_evidence_index.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/active_research_board.md`.
- Updated `research/method_matrix.md`.
- Updated `research/annotated_bibliography.md`.
- Updated `research/conference_challenge_watchlist.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

The source index covers 12 sources and records these decisions:

- GeoCalib: first deep baseline after real frames.
- AnyCalib: second baseline after GeoCalib.
- deep_vp: first traffic-specific VP preview after intrinsic baselines.
- TrafficLab-3D: map/satellite branch only.
- RoundaboutHD: blocked until access approval.
- SOFI: defer until line-rich branch.
- RCooper and TUMTraf-V2X: defer to multimodal branch.
- RESOLVE: watch and defer.
- AI City Challenge 2026: watchlist only.
- DriveX/TUMTraf BEV-fusion report: validation warning.
- CalibAnyView: track, not first-wave.

### Verify

Verification commands:

```bash
python3 scripts/build_external_source_index.py --help
python3 scripts/build_external_source_index.py \
  --registry data/external_sources/calibration_source_registry.json \
  --output-json research/results/external_source_index_20260705.json \
  --output-md research/results/external_source_index_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1v_external_source_index_manifest.json \
  --command "external source registry, source-index generator, generated source report, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs data/external_sources/calibration_source_registry.json scripts/build_external_source_index.py scripts/run_regression_checks.py research/results/external_source_index_20260705.json research/results/external_source_index_20260705.md research/loop_1v_external_source_evidence_index.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/annotated_bibliography.md research/conference_challenge_watchlist.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs data/external_sources/calibration_source_registry.json scripts/build_external_source_index.py scripts/run_regression_checks.py research/results/external_source_index_20260705.json research/results/external_source_index_20260705.md research/loop_1v_external_source_evidence_index.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/annotated_bibliography.md research/conference_challenge_watchlist.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1V external source evidence index"
```

Verified evidence:

- Source-index generator CLI prints expected help.
- Generated source index reports `validation_status=ready`.
- Generated source index covers 12 sources.
- Generated source index marks GeoCalib, AnyCalib, and deep_vp as first-wave sources.
- Generated source index marks RoundaboutHD as currently blocked.
- Generated source index keeps the claim level at Level 0.
- Regression validates the source-index builder and fails an intentionally broken registry.
- Generated index includes provenance.
- Existing homography, scene-card, access-review, approval-request, post-approval workflow, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1v_external_source_index_manifest.json`.

### Result

Loop 1V gives the project a structured external-source backbone. Future baseline decisions can now cite a generated source index, while the claim boundary remains conservative: source evidence does not equal local reproduction.

### Next Loop

If approval remains unavailable, the next non-data loop should convert the first-wave source decisions into per-method run readiness packets for GeoCalib, AnyCalib, and deep_vp, including exact output fields expected before a repo attempt note can claim local reproduction.

## Loop 1W: First-Wave Baseline Readiness Packets

Date: 2026-07-05

### Plan

- Convert first-wave source decisions into method-level readiness packets.
- Require consistency between `research/results/external_source_index_20260705.json` and `data/external_baselines/first_wave_baselines.json`.
- Emit method blockers, required output fields, command templates, claim boundaries, and provenance.
- Keep GeoCalib, AnyCalib, and deep_vp blocked until approved scene intake and dependency setup exist.
- Regression-test valid packet generation and a broken baseline config.
- Update workflow, board, method, external-baseline contract, provenance, evidence, and top-level plan docs.

### Implement

- Added `scripts/build_first_wave_readiness_packets.py`.
- Added `research/results/first_wave_baseline_readiness_20260705.json`.
- Added `research/results/first_wave_baseline_readiness_20260705.md`.
- Added `research/loop_1w_first_wave_readiness_packets.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/active_research_board.md`.
- Updated `research/method_matrix.md`.
- Updated `research/external_baseline_execution_contract.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

Generated readiness packet statuses:

- GeoCalib: `ready_for_scene_specific_planning`, execution `blocked_until_scene_and_install`
- AnyCalib: `ready_for_scene_specific_planning`, execution `blocked_until_scene_and_install`
- deep_vp: `ready_for_scene_specific_planning`, execution `blocked_until_scene_and_install`

Each packet records:

- source decision and source URLs
- claim boundary
- required record fields
- minimum output requirements
- scene-intake, method-plan, setup, run, record, and validation command templates
- forbidden claims until output artifacts and validated repo attempt notes exist

### Verify

Verification commands:

```bash
python3 scripts/build_first_wave_readiness_packets.py --help
python3 scripts/build_first_wave_readiness_packets.py \
  --source-index research/results/external_source_index_20260705.json \
  --baseline-config data/external_baselines/first_wave_baselines.json \
  --output-json research/results/first_wave_baseline_readiness_20260705.json \
  --output-md research/results/first_wave_baseline_readiness_20260705.md \
  --date 2026-07-05
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py scripts/build_first_wave_readiness_packets.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1w_first_wave_readiness_manifest.json \
  --command "first-wave baseline readiness packet generator, generated packets, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_first_wave_readiness_packets.py scripts/run_regression_checks.py data/external_baselines/first_wave_baselines.json research/results/external_source_index_20260705.json research/results/first_wave_baseline_readiness_20260705.json research/results/first_wave_baseline_readiness_20260705.md research/loop_1w_first_wave_readiness_packets.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/external_baseline_execution_contract.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/build_first_wave_readiness_packets.py scripts/run_regression_checks.py research/results/first_wave_baseline_readiness_20260705.json research/results/first_wave_baseline_readiness_20260705.md research/loop_1w_first_wave_readiness_packets.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/external_baseline_execution_contract.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1W first-wave baseline readiness packets"
```

Verified evidence:

- Readiness packet generator CLI prints expected help.
- Generated packet report has `packet_status=ready`.
- Report contains exactly GeoCalib, AnyCalib, and deep_vp packets.
- Every packet keeps execution blocked until scene and install gates pass.
- GeoCalib packet requires intrinsics output.
- deep_vp packet requires vanishing-point output.
- Regression validates the generator and fails an intentionally broken baseline config.
- Generated packet report includes provenance.
- Existing homography, scene-card, access-review, approval-request, post-approval workflow, source-index, scene-intake bundle, repo-attempt, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Script syntax compilation passes with bytecode cache redirected to `/private/tmp/cats_pycache`.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1w_first_wave_readiness_manifest.json`.

### Result

Loop 1W turns the first-wave baseline order into method-level readiness contracts. Future repo attempts now have a concrete checklist for the outputs and records needed before local reproduction can be claimed.

### Next Loop

If approval remains unavailable, the next non-data loop should add a repo-attempt packet template that can be filled after each external method run and checked against the readiness packet.

## Loop 1X: Repo Attempt Packet Gate

Date: 2026-07-05

### Plan

- Add a machine-readable repo-attempt packet gate for first-wave external baselines.
- Bind GeoCalib, AnyCalib, and deep_vp attempt packets to the first-wave readiness packet by path and SHA256.
- Require completed packets to include scene-intake bundle, scene card, frame manifest, run plan, output JSON, frame list, run manifest, dependency install approval, filled method-specific record fields, satisfied readiness requirements, and a Markdown attempt note that passes `--require-output`.
- Generate current RoundaboutHD candidate packet templates without claiming any local run.
- Regression-test template validation, complete validation, and broken readiness mismatch failure.
- Update workflow, board, method, repo-attempt, external-baseline, provenance, evidence, and top-level plan docs.

### Implement

- Added `scripts/build_repo_attempt_packet.py`.
- Added `scripts/validate_repo_attempt_packet.py`.
- Added `research/repo_attempt_packet_contract.md`.
- Added `research/loop_1x_repo_attempt_packet_gate.md`.
- Added `research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json`.
- Added `research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.md`.
- Added `research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json`.
- Added `research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.md`.
- Added `research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json`.
- Added `research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/repo_attempt_templates.md`.
- Updated `research/external_baseline_execution_contract.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/active_research_board.md`.
- Updated `research/method_matrix.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

Generated current packet templates:

- GeoCalib: `template_ready`
- AnyCalib: `template_ready`
- deep_vp: `template_ready`

The templates intentionally remain Level 0 planning evidence. They bind the future attempt shape to the readiness packet, but they do not prove access approval, real scene registration, dependency installation, output generation, or empirical calibration.

### Verify

Verification commands:

```bash
python3 scripts/build_repo_attempt_packet.py --help
python3 scripts/validate_repo_attempt_packet.py --help
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/build_repo_attempt_packet.py scripts/validate_repo_attempt_packet.py scripts/run_regression_checks.py
python3 scripts/run_regression_checks.py
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_20260705.json \
  --method geocalib \
  --scene-id roundabouthd_candidate_scene \
  --output-json research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.md \
  --date 2026-07-05
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_20260705.json \
  --method anycalib \
  --scene-id roundabouthd_candidate_scene \
  --output-json research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.md \
  --date 2026-07-05
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_20260705.json \
  --method deep_vp \
  --scene-id roundabouthd_candidate_scene \
  --output-json research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.md \
  --date 2026-07-05
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1x_repo_attempt_packet_manifest.json \
  --command "repo-attempt packet builder, validator, generated first-wave packet templates, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_repo_attempt_packet.py scripts/validate_repo_attempt_packet.py scripts/run_regression_checks.py research/repo_attempt_packet_contract.md research/loop_1x_repo_attempt_packet_gate.md research/results/first_wave_baseline_readiness_20260705.json research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.md research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.md research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.md research/repo_attempt_templates.md research/external_baseline_execution_contract.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/build_repo_attempt_packet.py scripts/validate_repo_attempt_packet.py scripts/run_regression_checks.py research/repo_attempt_packet_contract.md research/loop_1x_repo_attempt_packet_gate.md research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.md research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.md research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.md research/repo_attempt_templates.md research/external_baseline_execution_contract.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/output_provenance_contract.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1X repo attempt packet gate"
```

Verified evidence:

- Packet builder CLI prints expected help.
- Packet validator CLI prints expected help.
- New scripts and regression suite compile.
- Regression validates template packets, rejects incomplete packets under `--require-complete`, validates a synthetic completed packet, and rejects a broken readiness mismatch.
- Generated GeoCalib, AnyCalib, and deep_vp packet templates all report `template_ready`.
- Each generated packet validates against the current first-wave readiness JSON.
- Generated packets include provenance and artifact records.
- Existing homography, scene-card, access-review, approval-request, post-approval workflow, source-index, readiness, scene-intake bundle, repo-attempt note, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1x_repo_attempt_packet_manifest.json`.

### Result

Loop 1X closes the post-run evidence gap for first-wave external baselines. A future GeoCalib, AnyCalib, or deep_vp attempt now needs both a Markdown attempt note and a readiness-bound JSON packet before it can be described as locally attempted.

### Next Loop

If approval remains unavailable, the next non-data loop should add a comparison-readiness gate that defines the minimum local geometry, visual review, and downstream sensitivity evidence required before first-wave external outputs can be compared or used in mentor-facing claims.

## Loop 1Y: Comparison Readiness Gate

Date: 2026-07-05

### Plan

- Add a Level 5 comparison-readiness gate before learned-baseline outputs can be compared, ranked, or used in mentor-facing comparison claims.
- Require scene evidence, homography annotations, local homography output, visual review, temporal stability, downstream sensitivity, completed repo-attempt packets, same-frame manifest agreement, and comparison summary.
- Generate the current RoundaboutHD candidate report as a blocked planning artifact.
- Regression-test blocked-current, structural validation, hard-gate rejection, synthetic complete success, and broken external-packet failure.
- Update workflow, benchmark, claim, board, method, provenance, handoff, evidence, and top-level plan docs.

### Implement

- Added `scripts/build_comparison_readiness_report.py`.
- Added `scripts/validate_comparison_readiness_report.py`.
- Added `research/comparison_readiness_contract.md`.
- Added `research/loop_1y_comparison_readiness_gate.md`.
- Added `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json`.
- Added `research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md`.
- Updated `scripts/build_handoff_packet.py`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/external_baseline_execution_contract.md`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/claim_evidence_rubric.md`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/handoff_packet_contract.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/active_research_board.md`.
- Updated `research/method_matrix.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.

### Apply

Generated current comparison-readiness report:

- scene: `roundabouthd_candidate_scene`
- status: `blocked_missing_scene_evidence`
- claim level: `0`
- ready external methods: none

This status is intentional. The current workspace has source decisions, readiness packets, and repo-attempt templates, but it does not have approved scene artifacts, local controls, completed external outputs, or a comparison summary.

### Verify

Verification commands:

```bash
python3 scripts/build_comparison_readiness_report.py --help
python3 scripts/validate_comparison_readiness_report.py --help
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/build_comparison_readiness_report.py scripts/validate_comparison_readiness_report.py
python3 scripts/build_comparison_readiness_report.py \
  --scene-id roundabouthd_candidate_scene \
  --repo-attempt-packets research/results/roundabouthd_candidate_scene_geocalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_anycalib_repo_attempt_packet_20260705.json research/results/roundabouthd_candidate_scene_deep_vp_repo_attempt_packet_20260705.json \
  --output-json research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json \
  --output-md research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md \
  --date 2026-07-05
python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json
python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json \
  --require-comparison
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/validate_repo_attempt_packet.py scripts/validate_comparison_readiness_report.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py scripts/build_first_wave_readiness_packets.py scripts/build_repo_attempt_packet.py scripts/build_comparison_readiness_report.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1y_comparison_readiness_manifest.json \
  --command "comparison-readiness builder, validator, generated blocked report, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_comparison_readiness_report.py scripts/validate_comparison_readiness_report.py scripts/build_handoff_packet.py scripts/run_regression_checks.py research/comparison_readiness_contract.md research/loop_1y_comparison_readiness_gate.md research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md research/external_baseline_execution_contract.md research/benchmark_protocol.md research/claim_evidence_rubric.md research/output_provenance_contract.md research/handoff_packet_contract.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/build_comparison_readiness_report.py scripts/validate_comparison_readiness_report.py scripts/build_handoff_packet.py scripts/run_regression_checks.py research/comparison_readiness_contract.md research/loop_1y_comparison_readiness_gate.md research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.md research/external_baseline_execution_contract.md research/benchmark_protocol.md research/claim_evidence_rubric.md research/output_provenance_contract.md research/handoff_packet_contract.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1Y comparison readiness gate"
```

Verified evidence:

- Builder CLI prints expected help.
- Validator CLI prints expected help.
- New scripts compile.
- Current generated report is structurally valid.
- Current generated report fails `--require-comparison`, as intended, because scene evidence, local controls, visual review, stability, downstream sensitivity, completed external packets, and comparison summary are absent.
- Regression validates blocked-current, structural, hard-fail, complete synthetic, and broken-packet paths.
- Existing homography, scene-card, access-review, approval-request, post-approval workflow, source-index, readiness, repo-attempt packet, scene-intake bundle, repo-attempt note, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1y_comparison_readiness_manifest.json`.

### Result

Loop 1Y creates the comparison entry gate. Future external outputs cannot be compared or used in mentor-facing ranking language until the hard comparison-readiness validator passes.

### Next Loop

If approval remains unavailable, the next non-data loop should add a paper-facing evaluation matrix that maps each claim level to tables, plots, and approved wording for the eventual first real scene.

## Loop 1Z: Paper Evaluation Matrix

Date: 2026-07-05

### Plan

- Add a paper-facing matrix that maps claim Levels 0 through 8 to paper sections, required artifacts, tables, plots, metrics, validators, source anchors, allowed wording, and forbidden wording.
- Use the source index, first-wave readiness packets, comparison-readiness report, claim rubric, benchmark protocol, method matrix, and evidence ledger as inputs.
- Generate the current dated matrix and require current-workspace consistency.
- Regression-test valid generation, schema validation, missing-level failure, forbidden allowed-wording failure, and current-consistency failure.
- Update workflow, benchmark, claim, board, method, provenance, evidence, top-level plan, and loop documentation.
- Stop after final verification and manifest recording; do not start another automatic loop.

### Implement

- Added `scripts/build_paper_evaluation_matrix.py`.
- Added `scripts/validate_paper_evaluation_matrix.py`.
- Added `research/paper_evaluation_matrix_contract.md`.
- Added `research/loop_1z_paper_evaluation_matrix.md`.
- Added `research/results/paper_evaluation_matrix_20260705.json`.
- Added `research/results/paper_evaluation_matrix_20260705.md`.
- Updated `scripts/run_regression_checks.py`.
- Updated `research/output_provenance_contract.md`.
- Updated `research/benchmark_protocol.md`.
- Updated `research/claim_evidence_rubric.md`.
- Updated `research/multi_agent_reproduction_workflow.md`.
- Updated `research/active_research_board.md`.
- Updated `research/method_matrix.md`.
- Updated `research/evidence_ledger.md`.
- Updated `camera_calibration_deep_research_plan.md`.
- Updated `research/loop_log.md`.

### Apply

Generated current paper evaluation matrix:

- matrix status: `ready_for_planning`
- maximum reportable claim level: `1`
- empirical real-scene claims allowed: `false`
- ready levels: 0 and 1
- blocked levels: 2 through 8

The current matrix supports source-backed planning and local tooling/synthetic-fixture readiness only. It does not support real-scene calibration, learned-method ranking, metric traffic analytics, research contribution, or AV-like behavior claims.

### Verify

Verification commands:

```bash
python3 scripts/build_paper_evaluation_matrix.py --help
python3 scripts/validate_paper_evaluation_matrix.py --help
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/build_paper_evaluation_matrix.py scripts/validate_paper_evaluation_matrix.py
python3 scripts/build_paper_evaluation_matrix.py \
  --output-json research/results/paper_evaluation_matrix_20260705.json \
  --output-md research/results/paper_evaluation_matrix_20260705.md \
  --date 2026-07-05
python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_20260705.json
python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_20260705.json \
  --require-current-consistency
python3 scripts/run_regression_checks.py
env PYTHONPYCACHEPREFIX=/private/tmp/cats_pycache \
  python3 -m py_compile scripts/extract_frames.py scripts/compute_homography.py scripts/validate_homography_points.py scripts/score_homography_stability.py scripts/perturb_homography.py scripts/summarize_calibration_outputs.py scripts/record_run_manifest.py scripts/run_regression_checks.py scripts/provenance.py scripts/validate_scene_card.py scripts/analyze_trajectory_sensitivity.py scripts/validate_repo_attempt_note.py scripts/validate_repo_attempt_packet.py scripts/validate_comparison_readiness_report.py scripts/validate_paper_evaluation_matrix.py scripts/plan_external_baseline_run.py scripts/run_external_baseline.py scripts/build_scene_readiness_report.py scripts/validate_visual_review_note.py scripts/build_handoff_packet.py scripts/score_public_sample_candidates.py scripts/validate_access_review_note.py scripts/validate_scene_intake_bundle.py scripts/build_access_approval_request.py scripts/build_scene_card_from_access_review.py scripts/plan_post_approval_scene_workflow.py scripts/build_external_source_index.py scripts/build_first_wave_readiness_packets.py scripts/build_repo_attempt_packet.py scripts/build_comparison_readiness_report.py scripts/build_paper_evaluation_matrix.py
rg -n "TO[D]O|TB[D]|[^[:ascii:]]" research scripts experiments data camera_calibration_deep_research_plan.md
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/loop_1z_paper_evaluation_matrix_manifest.json \
  --command "paper evaluation matrix builder, validator, generated matrix, regression fixtures, workflow documentation, compile check, and hygiene scan" \
  --exit-code 0 \
  --inputs scripts/build_paper_evaluation_matrix.py scripts/validate_paper_evaluation_matrix.py scripts/run_regression_checks.py research/paper_evaluation_matrix_contract.md research/loop_1z_paper_evaluation_matrix.md research/results/paper_evaluation_matrix_20260705.json research/results/paper_evaluation_matrix_20260705.md research/output_provenance_contract.md research/benchmark_protocol.md research/claim_evidence_rubric.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --outputs scripts/build_paper_evaluation_matrix.py scripts/validate_paper_evaluation_matrix.py scripts/run_regression_checks.py research/paper_evaluation_matrix_contract.md research/loop_1z_paper_evaluation_matrix.md research/results/paper_evaluation_matrix_20260705.json research/results/paper_evaluation_matrix_20260705.md research/output_provenance_contract.md research/benchmark_protocol.md research/claim_evidence_rubric.md research/multi_agent_reproduction_workflow.md research/active_research_board.md research/method_matrix.md research/evidence_ledger.md camera_calibration_deep_research_plan.md research/loop_log.md \
  --notes "Loop 1Z paper evaluation matrix"
```

Verified evidence:

- Builder CLI prints expected help.
- Validator CLI prints expected help.
- New scripts compile.
- Current generated matrix is structurally valid.
- Current generated matrix passes the conservative workspace consistency gate.
- Regression validates matrix generation, shape, current claim ceiling, Level 5 comparison-gate linkage, missing-level rejection, forbidden allowed-wording rejection, and current-consistency rejection.
- Existing homography, scene-card, access-review, approval-request, post-approval workflow, source-index, readiness, repo-attempt packet, comparison-readiness, scene-intake bundle, repo-attempt note, visual review, handoff, public-sample scoring, external baseline planning, scene readiness, frame-extraction, trajectory sensitivity, and summary checks still pass.
- Hygiene scan across research, scripts, experiments, and data returns no placeholder or non-ASCII matches.
- Run manifest is recorded at `research/run_manifests/loop_1z_paper_evaluation_matrix_manifest.json`.

### Result

Loop 1Z creates the final paper-facing reporting gate for the current non-data phase. The project may now draft a precise paper plan, but the current maximum reportable claim level remains 1.

### Stop Condition

Loop 1Z is the final loop for this work session. No further automatic loop should begin without a new user request.

## Loop 2: First Real-Scene Calibration Proof-Run

Date: 2026-07-05

### Plan

- Break the standing data blocker by ingesting one public, license-clear fixed-roadside clip and running the full built pipeline on real pixels: scene card -> frame extraction -> homography -> temporal stability -> trajectory sensitivity.
- Keep it a bounded proof-run: no learned baselines, no dependency installs. Label all metric outputs as scale-assumed until ground truth exists.

### Implement / Apply

- Downloaded "A intersection with traffic in Chiang Mai, Thailand" (Wikimedia Commons, CC BY-SA 4.0, uploader Amada44) to `data/raw_videos/chiangmai_intersection.ogv` (sha256 1fea03b9...4d60d4, 1920x1080, 29.97 fps, 14.48 s). Confirmed a fixed camera by inspection.
- Registered `data/scenes/chiangmai_intersection.json`; passes `validate_scene_card.py --require-storage --strict` (checksum verified). [Level 2]
- Extracted 29 frames via `extract_frames.py`; `manifest.json` carries per-frame hashes + provenance.
- Annotated 4 coplanar road points (assumed 12x8 m rectangle) -> `compute_homography.py`. Independent stop-line check point projects to world Y = -0.04 m (lands within 4 cm of the fitted line). Visual overlay saved. [Level 3, scale assumed]
- Measured camera drift t=1s->t=13s by ORB+RANSAC (1686 inliers): ~33 px median background displacement. Built the drifted-frame homography from auto-propagated corners; `score_homography_stability.py` on quad-interior anchors -> median 1.23 m, mean 1.28 m, p95 1.96 m, max 2.14 m world drift. [Level 4]
- `analyze_trajectory_sensitivity.py` on an in-quad probe track through both real homographies: drift alone -> position RMSE 1.16 m, mean-speed delta 0.70 m/s. [illustrative, below Level 6]
- Wrote `research/results/loop_02_chiangmai_intersection_first_real_scene.md` and `..._summary.md`/`.csv`.

### Verify

```bash
python3 scripts/validate_scene_card.py --card data/scenes/chiangmai_intersection.json --require-storage --strict
python3 scripts/validate_homography_points.py --points data/annotations/homography_points.chiangmai_intersection.json
python3 scripts/compute_homography.py --points ... --output outputs/homography/chiangmai_intersection_homography.json
python3 scripts/score_homography_stability.py --results <t1> <t13> --anchors ... --output ...
python3 scripts/analyze_trajectory_sensitivity.py --tracks ... --homographies <t1> <t13> --output ...
python3 scripts/run_regression_checks.py            # passed
python3 -m py_compile scripts/*.py                  # passed
```

- Regression suite passes; all scripts compile; hygiene scan clean.
- Run manifest: `research/run_manifests/loop_02_first_real_scene_manifest.json`.

### Result

The project reached its first real-data results, moving from Level 1 (synthetic smoke test) to Level 4 (temporal drift detection) on real footage. Key empirical finding: a nominally fixed roadside camera drifts ~33 px over 12 s, which under the assumed scale is ~1.2 m median ground error and ~0.7 m/s speed error if a static calibration is reused  -  direct support for the temporal-calibration hypothesis. Scale remains assumed, so no metric-speed claim is made (Level 6 still blocked). Real negative result: the near-field calibration does not cover the mid-field traffic lanes.

### Next Loop

Calibrate the mid-field road plane so real vehicle tracks project sanely, then pursue a measured distance or an approved ground-truth dataset (e.g. BrnoCompSpeed) to convert geometry into Level 6 metric analytics.
