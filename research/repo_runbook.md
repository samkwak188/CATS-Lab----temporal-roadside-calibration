# Repository Runbook

Date: 2026-07-04  
Purpose: Define how to approach each relevant repository without losing time to unclear setup.

## Runbook Rules

- Record exact commit hash after cloning any repo.
- Do not install heavy dependencies until the method is selected for the current loop.
- Prefer inference/demo commands before training commands.
- Save all outputs under `outputs/<method_name>/`.
- Keep a method in "inspected" status until it produces a local artifact.
- If setup exceeds its timebox, document the blocker and move to the next baseline.
- Validate every external repo attempt note with `scripts/validate_repo_attempt_note.py`.
- Use `--require-output` whenever a note claims that a local artifact was produced.

## Local Baseline

### Manual Homography

Local files:

- `scripts/extract_frames.py`
- `scripts/validate_scene_card.py`
- `scripts/compute_homography.py`
- `scripts/validate_homography_points.py`
- `experiments/loop_01_manual_homography/README.md`

Expected outputs:

- validated scene card JSON
- extracted frame images
- frame images, `manifest.csv`, and provenanced `manifest.json` from `scripts/extract_frames.py`
- homography JSON
- optional BEV warped image
- optional temporal stability JSON

Quality gate:

- scene card passes `scripts/validate_scene_card.py --require-storage --strict`
- frame manifest JSON exists and includes frame hashes
- point file validates
- at least 4 non-collinear correspondences
- reprojection error reported
- visual BEV alignment inspected
- anchor drift scored when more than one homography exists

### Homography Stability Scoring

Local file:

- `scripts/score_homography_stability.py`

Expected outputs:

- `outputs/homography/<scene>_stability.json`
- anchor displacement from a reference homography
- consecutive drift between homography outputs

Candidate command:

```bash
python3 scripts/score_homography_stability.py \
  --results outputs/homography/<scene>_frame_000.json outputs/homography/<scene>_frame_300.json \
  --output outputs/homography/<scene>_stability.json \
  --image-width 1920 \
  --image-height 1080
```

Decision rule:

Use this before claiming temporal stability. A single low reprojection error does not prove that speed, braking, or reward features are stable over time.

### Synthetic Homography Perturbation

Local file:

- `scripts/perturb_homography.py`

Expected outputs:

- controlled shifted, rotated, or scaled homography JSON files
- perturbation metadata embedded in each output

Candidate command:

```bash
python3 scripts/perturb_homography.py \
  --input outputs/homography/<scene>_reference.json \
  --output outputs/homography/<scene>_shift_x_5px.json \
  --label shift_x_5px \
  --image-translate 5 0 \
  --normalize
```

Decision rule:

Use only as a sensitivity fixture. It can verify scoring machinery and threshold behavior, but it cannot prove real-world calibration robustness.

### Calibration Output Summarization

Local file:

- `scripts/summarize_calibration_outputs.py`

Expected outputs:

- `research/results/calibration_output_summary.md`
- `outputs/homography/calibration_output_summary.csv`

Candidate command:

```bash
python3 scripts/summarize_calibration_outputs.py \
  --inputs outputs/homography/*.json \
  --markdown research/results/calibration_output_summary.md \
  --csv outputs/homography/calibration_output_summary.csv
```

Decision rule:

Run after every loop that creates calibration JSON outputs. The Markdown table is for research review; the CSV is for later plotting or statistical analysis.

### Trajectory Feature Sensitivity

Local file:

- `scripts/analyze_trajectory_sensitivity.py`

Expected outputs:

- `outputs/trajectory_sensitivity/<scene>_sensitivity.json`
- projected track samples
- speed and acceleration summaries
- optional TTC and THW summaries
- deltas versus a reference homography

Candidate command:

```bash
python3 scripts/analyze_trajectory_sensitivity.py \
  --tracks data/annotations/<scene>_tracks.json \
  --homographies outputs/homography/<scene>_reference.json outputs/homography/<scene>_candidate.json \
  --output outputs/trajectory_sensitivity/<scene>_sensitivity.json
```

Decision rule:

Run before interpreting speed, braking, reward, or AV-like behavior features. A calibration method is downstream-useful only if feature deltas stay within scene-appropriate thresholds.

## Deep Calibration Repos

## External Repo Attempt Gate

Before a repository changes status from `source verified` to `attempted`, create an attempt note under `research/results/` and validate it:

```bash
python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<method>_attempt_<YYYYMMDD>.md
```

If the note reports a generated artifact, run:

```bash
python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<method>_attempt_<YYYYMMDD>.md \
  --require-output
```

Decision rule:

A repo can be called source-inspected with explicit `not_run` or `not_applicable` warnings. It can be called locally attempted only when the command, environment, input scene/frame provenance, output path, metrics, and decision fields are populated enough for the validator to pass. It can be called locally reproduced only when `--require-output` passes and the claim level in `research/claim_evidence_rubric.md` permits that wording.

## External Baseline Run Planning

Before installing or running GeoCalib, AnyCalib, or deep_vp, generate a run plan:

```bash
python3 scripts/plan_external_baseline_run.py \
  --method <geocalib|anycalib|deep_vp> \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --plan-json research/results/<scene>_<method>_run_plan.json \
  --plan-md research/results/<scene>_<method>_run_plan.md
```

The plan consumes `data/external_baselines/first_wave_baselines.json`, writes a frame-list file under `outputs/<method>/<scene>/`, embeds provenance, and emits the setup/run/manifest/attempt-note validation commands.

Use dry-run mode before heavy dependency setup:

```bash
python3 scripts/run_external_baseline.py \
  --method <geocalib|anycalib|deep_vp> \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-dir outputs/<method>/<scene> \
  --output-json outputs/<method>/<scene>/<method>_dry_run.json \
  --dry-run
```

Decision rule:

A generated run plan is not an external repo attempt. A dry-run output is not a calibration output. They are pre-execution gates that prove input and provenance wiring before an output-producing attempt.

## Loop 1G Reproduction Order

Use this order once a strict-registered frame set exists:

1. GeoCalib on 5 to 10 extracted frames.
2. AnyCalib on the exact same frames.
3. deep_vp preview/inference on frames or a short clip.
4. TrafficLab-3D only if a map/satellite image exists.
5. BrnoCompSpeed only as a timeboxed benchmark attempt.

Do not start RESOLVE, RCooper, TUMTraf-V2X, MamV2XCalib, or UniCalib until the project explicitly selects the multimodal branch and has storage/GPU/data-access approval.

### GeoCalib

Repo: https://github.com/cvg/GeoCalib  
Priority: first modern deep baseline  
Validated source-inspection note: `research/results/geocalib_attempt_20260705.md`  
Run-plan method ID: `geocalib`  
Expected output: intrinsics, gravity, horizon/grid visualizations if demo is used

Candidate setup:

```bash
git clone https://github.com/cvg/GeoCalib.git external/GeoCalib
cd external/GeoCalib
python3 -m pip install -e .
```

Candidate inference direction:

```python
from geocalib import GeoCalib
model = GeoCalib()
image = model.load_image("path/to/frame.jpg")
result = model.calibrate(image)
```

Risks:

- dependency or PyTorch version mismatch
- no GPU may slow inference
- principal point default assumption may matter for cropped CCTV footage

Decision rule:

Run GeoCalib on the same extracted frames as manual homography. Compare temporal variance of FoV/gravity and visual horizon plausibility.

### AnyCalib

Repo: https://github.com/javrtg/AnyCalib  
Priority: second modern deep baseline  
Validated source-inspection note: `research/results/anycalib_attempt_20260705.md`  
Run-plan method ID: `anycalib`  
Expected output: intrinsics for chosen camera model, dense rays/FoV field

Use when:

- camera may be cropped, distorted, stretched, or wide-angle
- intrinsic estimates from GeoCalib look unstable

Risks:

- intrinsic-only output does not solve road-plane pose
- still requires model-choice decisions

Decision rule:

Use AnyCalib to compare intrinsic/distortion models, then combine with homography/VP methods for extrinsics.

### Perspective Fields

Repo: https://github.com/jinlinyi/PerspectiveFields  
Priority: backup/general geometry baseline  
Expected output: up-vectors, latitude, perspective-field visualization

Decision rule:

Run if GeoCalib setup is blocked or if additional interpretability is needed.

Official repo notes:

- The repository provides a minimal-dependency inference branch.
- Outputs include perspective fields and camera parameters such as roll, pitch, vertical FoV, and optionally principal point.
- Use it as a diagnostic visualization rather than a full traffic-camera calibration solution.

### SOFI

Repo: https://github.com/SebastianJanampa/SOFI  
Priority: line-transformer baseline  
Expected output: zenith VP, horizon line, FoV

Risks:

- CUDA extension setup
- assumptions fit urban/line-rich scenes better than low-line rural/highway scenes

Decision rule:

Use after manual homography and GeoCalib/AnyCalib. Useful for transformer architecture comparisons.

### CTRL-C

Repo: https://github.com/jwlee-vcl/CTRL-C  
Priority: older line-transformer reference  
Expected output: vanishing points, focal length/FoV, horizon-line-related calibration outputs

Decision rule:

Treat as an architecture and benchmark reference for SOFI and TLCalib. Run only if the project needs a line-transformer baseline and SOFI setup is blocked or insufficient.

### WildCamera

Repo: https://github.com/ShngJZ/WildCamera  
Priority: intrinsic-only reference  
Expected output: 4-DoF intrinsic estimates from monocular 3D priors

Risks:

- large model/data requirements
- intrinsic-focused output does not solve road-plane homography by itself

Decision rule:

Defer unless the research needs a broad monocular intrinsic baseline beyond GeoCalib and AnyCalib.

## Traffic-Specific Repos

### deep_vp

Repo: https://github.com/kocurvik/deep_vp  
Priority: first traffic-specific calibration repo  
Validated source-inspection note: `research/results/deep_vp_attempt_20260705.md`  
Run-plan method ID: `deep_vp`  
Expected output: vehicle vanishing point predictions and calibration file

Known repo commands from README:

```bash
python preview_heatmap.py -b 32 -ps 25.0 -cd 10 -exp 1 -r 75 /path/to/video/or/images
```

Risks:

- pretrained model download required
- dataset-specific evaluation paths
- object detection prerequisites for full evaluation

Decision rule:

Try preview/inference before full BrnoCompSpeed evaluation. Compare predicted VPs to manual road-line/horizon estimates.

### TrafficLab-3D

Repo: https://github.com/duy-phamduc68/TrafficLab-3D  
Priority: practical workflow reference  
Expected output: CCTV-to-satellite projection, tracking, speed/orientation, visualization

Use when:

- map/satellite image is available
- the research needs a complete downstream traffic-analysis example

Risks:

- prototype/monolithic project
- staged/manual calibration; not a direct automatic calibration solution

Decision rule:

Inspect workflow and data schema before running. Borrow concepts, not architecture, unless the repo fits the lab data closely.

## Heavy / Deferred Repos

| Repo | Reason to Defer |
|---|---|
| https://github.com/zjutcvg/DiffCalib | diffusion setup and checkpoints likely heavier than first-loop needs |
| https://github.com/JunyuanDeng/DM-Calib | GPU-heavy intrinsic-only baseline |
| https://github.com/ShngJZ/WildCamera | useful, but less directly traffic-specific than GeoCalib/AnyCalib |
| https://github.com/zhuyaoye/MamV2XCalib | requires V2X/LiDAR-style data to be meaningful |
| https://github.com/robot-learning-freiburg/MDPCalib | ROS/LiDAR workflow; valuable only if cross-sensor data is available |
| https://github.com/han-15/UniCalib | CUDA/depth-preprocessing setup; sensor-assisted rather than video-only |

## Repo Evaluation Template

When a repo is attempted, log:

```text
Repo:
Commit:
Environment:
Input data:
Command:
Output files:
Runtime:
Failure or success:
Metric:
Decision:
```
