# Multi-Agent Dynamic Research Workflow

Date: 2026-07-04  
Purpose: Define how to run camera-calibration research loops with clear roles, evidence gates, and reproducible handoffs.

## Operating Principle

Every loop must follow:

```text
plan -> implement -> apply -> verify -> document -> next decision
```

No method is considered "attempted" until it produces a local artifact or a documented blocker with exact command, environment, source, and a passing repo-attempt validation check.

## Agent Roles

These roles can be handled by people, Codex subagents, or explicit sections in the loop log. The same person can hold multiple roles, but the handoff artifacts must remain separate.

| Role | Responsibility | Required Output |
|---|---|---|
| Lead integrator | Owns loop scope, avoids duplicate work, merges evidence into the workspace | `research/loop_log.md` entry |
| Literature scout | Checks primary papers, official repos, challenge pages, and dataset pages | updates to `research/evidence_ledger.md` and `research/annotated_bibliography.md` |
| Repo runner | Clones or installs one selected baseline, records exact commands and blockers | repo attempt note under `research/results/` |
| Geometry verifier | Validates annotations, homography, drift, and calibration metrics | JSON outputs under `outputs/` plus summary tables |
| Dataset steward | Tracks data source, license, access constraints, version, privacy limits, and scene-card validation | updates to `research/dataset_access_plan.md` plus `data/scenes/<scene>.json` |
| Downstream analyst | Connects calibration quality to speed, braking, trajectory, reward, and AV-like features | scene analysis under `research/results/` |

## Loop Handoff Contract

Every loop should leave these behind:

| Artifact | Purpose |
|---|---|
| command transcript or command list | proves what was run |
| external source index | records primary-source evidence, decisions, claim boundaries, and preconditions |
| first-wave readiness packet | records method-specific output requirements before scene-specific run plans |
| external baseline run plan | proves the source, input, output, and command contract before dependency setup |
| run manifest | records cwd, timestamp, command, exit code, environment, and file hashes |
| post-approval workflow plan | gives the exact scene-ingestion command sequence after approval and source storage |
| scene card | records source, license, privacy, checksum, and available ground truth |
| frame manifest JSON | records frame extraction parameters, source video metadata, frame paths, and frame hashes |
| scene readiness report | summarizes current claim ceiling and missing artifacts |
| visual-review note | records BEV, horizon/gravity, far-field, traffic-cue, and failure-mode inspection |
| handoff packet | bundles artifact hashes, claim ceiling, review decision, and next actions |
| source links | proves research evidence |
| output files | proves local application |
| metrics table | makes results comparable |
| failure notes | prevents repeating blocked setup |
| repo attempt validation result | proves external baseline notes are structurally complete |
| repo attempt packet | binds first-wave attempts to readiness requirements and artifact hashes |
| comparison-readiness report | proves local controls and completed external attempts are ready to compare |
| paper evaluation matrix | maps current evidence level to paper sections, tables, plots, metrics, validators, allowed wording, and forbidden wording |
| next-loop decision | preserves direction |

## Baseline Reproduction Queue

| Priority | Method | Source | Why It Is Here | First Local Target |
|---:|---|---|---|---|
| 1 | Manual homography | local scripts and OpenCV docs | minimum credible road-plane baseline | real fixed-roadside frame pair |
| 2 | Homography stability and synthetic drift | local scripts | tests temporal utility and threshold behavior | summarized drift tables |
| 3 | GeoCalib | https://github.com/cvg/GeoCalib | modern runnable intrinsics plus gravity baseline | 5 extracted traffic keyframes |
| 4 | AnyCalib | https://github.com/javrtg/AnyCalib | model-agnostic intrinsic/distortion baseline | same 5 keyframes |
| 5 | Perspective Fields | https://github.com/jinlinyi/PerspectiveFields | interpretable up-vector/latitude diagnostic | one traffic keyframe visualization |
| 6 | deep_vp | https://github.com/kocurvik/deep_vp | traffic-specific vehicle VP baseline | preview heatmap on traffic clip or frame folder |
| 7 | SOFI | https://github.com/SebastianJanampa/SOFI | transformer line-query calibration baseline | only after line-rich frame set exists |
| 8 | CTRL-C | https://github.com/jwlee-vcl/CTRL-C | older line-transformer reference for SOFI/TLCalib comparison | read-only unless SOFI is blocked |
| 9 | TrafficLab-3D | https://github.com/duy-phamduc68/TrafficLab-3D | CCTV-to-map downstream workflow | map/satellite-aligned scene |
| 10 | WildCamera | https://github.com/ShngJZ/WildCamera | monocular 4-DoF intrinsic reference | defer unless intrinsic-only comparison is needed |

## Dynamic Branching Rules

| Situation | Branch |
|---|---|
| lab video exists but no surveyed points | manual local-coordinate homography plus qualitative BEV |
| lab video plus measured distances exists | metric homography and speed/braking validation |
| satellite/map alignment exists | camera-to-satellite homography branch |
| wide-angle/fisheye evidence exists | AnyCalib, GeoCalib distorted mode, and wide-angle references |
| V2X/LiDAR data exists | TUMTraf-V2X, RCooper, RESOLVE, MamV2XCalib, MDPCalib, or UniCalib branch |
| no real video exists | use the public-sample intake gate; synthetic drift and repo-readiness loops only until a scene is approved |
| AV labels do not exist | use AV-like behavior or reward-feature language only |

## Public Sample Intake Gate

If lab footage is unavailable, score public candidates before downloading data:

```bash
python3 scripts/score_public_sample_candidates.py \
  --candidates data/public_samples/public_sample_candidates.json \
  --output-json research/results/public_sample_intake_scores_<YYYYMMDD>.json \
  --output-md research/results/public_sample_intake_decision_<YYYYMMDD>.md
```

The current Loop 1P decision is:

- lab-provided fixed-roadside footage remains priority 0 if approved
- RoundaboutHD is the first public fallback after license/redistribution review
- BrnoCompSpeed is a later speed/calibration benchmark
- Interstate-24 3D is a later multi-camera trajectory benchmark
- TUMTraf-V2X and RCooper are multimodal branch candidates

Do not create a real scene card for public data until access, license, storage, privacy, and redistribution notes are recorded.

## Public Access Review Gate

Before downloading a public sample or creating a scene card from it, write and validate an access review:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md
```

Before any public sample is downloaded, registered, extracted, or shown in derived visual outputs, require approval:

```bash
python3 scripts/validate_access_review_note.py \
  --note research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --require-approved
```

The access review is the handoff from Dataset steward to Lead integrator. It must cover official source URLs, access route, DOI/version when available, license evidence, citation, redistribution status, derived-output status, screenshot sharing, privacy review, storage plan, retention/deletion, and final approve/conditional/reject decision.

Current RoundaboutHD state: `research/results/roundabouthd_access_review_20260705.md` is valid but conditional. It intentionally fails `--require-approved`, so no RoundaboutHD download or scene card should be created yet.

If the review is conditional, generate the mentor/data-steward approval request packet:

```bash
python3 scripts/build_access_approval_request.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --candidate-scores research/results/public_sample_intake_scores_<YYYYMMDD>.json \
  --output-json research/results/<candidate>_approval_request_<YYYYMMDD>.json \
  --output-md research/results/<candidate>_approval_request_<YYYYMMDD>.md
```

This packet asks for explicit decisions about download, scene-card creation, frame extraction, screenshots/overlays, redistribution, license scope, privacy, storage/retention, and citation.

## Data Ingestion Gate

Before any real-data method comparison, require:

```bash
python3 scripts/plan_post_approval_scene_workflow.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene> \
  --storage-path data/raw_videos/<scene>.mp4 \
  --output-json research/results/<scene>_post_approval_workflow_plan.json \
  --output-md research/results/<scene>_post_approval_workflow_plan.md
```

The planner must report `workflow_status=ready_to_execute` before the sequence below is run. If it reports `blocked_access_review`, `blocked_storage_missing`, or `blocked_storage_not_file`, stop and return the plan to the Dataset steward.

```bash
python3 scripts/build_scene_card_from_access_review.py \
  --access-review research/results/<candidate>_access_review_<YYYYMMDD>.md \
  --scene-id <scene> \
  --storage-path /path/to/approved/source.mp4 \
  --output-card data/scenes/<scene>.json \
  --output-plan-json research/results/<scene>_scene_card_plan.json \
  --output-plan-md research/results/<scene>_scene_card_plan.md
```

The generator refuses access reviews that do not pass `--require-approved`. A generated draft without storage/checksum is not sufficient for frame extraction.

```bash
python3 scripts/validate_scene_card.py \
  --card data/scenes/<scene>.json \
  --require-storage \
  --strict
```

The input handoff must include:

- scene card path
- scene-card validation command and result
- raw video or dataset storage path
- frame manifest JSON path
- extracted frame paths used by the method
- readiness report JSON and Markdown paths

After frame extraction, run:

```bash
python3 scripts/build_scene_readiness_report.py \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --output-json research/results/<scene>_readiness_report.json \
  --output-md research/results/<scene>_readiness_report.md
```

## Result Aggregation Gate

Before comparing methods, run:

```bash
python3 scripts/summarize_calibration_outputs.py \
  --inputs outputs/homography/*.json \
  --markdown research/results/calibration_output_summary.md \
  --csv outputs/homography/calibration_output_summary.csv
```

The summary table is the required comparison artifact for homography and stability loops.

## Visual Review Gate

Before a geometry result is used in mentor-facing notes, write and validate a visual-review note:

```bash
python3 scripts/validate_visual_review_note.py \
  --note research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --require-artifacts
```

The note must inspect source-frame plausibility, BEV layout, near-field and far-field alignment, horizon/gravity plausibility when relevant, distortion/cropping/resizing, non-planar road risk, traffic overlays, quantitative cross-checks, and final accept/revise/reject decision.

## Mentor Handoff Packet

Before mentor-facing review, build a packet index:

```bash
python3 scripts/build_handoff_packet.py \
  --scene-id <scene> \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --readiness-report research/results/<scene>_readiness_report.json \
  --visual-review research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --output-json research/results/<scene>_handoff_packet.json \
  --output-md research/results/<scene>_handoff_packet.md
```

The packet is an index. It must not be used as a substitute for validators, run manifests, visual review, or artifact-specific result notes.

## Scene Intake Bundle Gate

Before method comparison or mentor-facing scene review, validate the complete intake bundle:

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

The bundle gate checks that approved access, strict scene-card validation, frame hashes, readiness claim ceiling, and handoff readiness are all present together. It is the final Loop 2A exit gate before learned baseline runs or mentor-facing scene claims.

## Repo Attempt Gate

Before selecting or reprioritizing an external baseline, rebuild the source index:

```bash
python3 scripts/build_external_source_index.py \
  --registry data/external_sources/calibration_source_registry.json \
  --output-json research/results/external_source_index_<YYYYMMDD>.json \
  --output-md research/results/external_source_index_<YYYYMMDD>.md
```

The source index is Level 0 evidence. It may justify a method decision, but it does not count as a local reproduction attempt.

Before dependency setup or scene-specific run planning for GeoCalib, AnyCalib, or deep_vp, build first-wave readiness packets:

```bash
python3 scripts/build_first_wave_readiness_packets.py \
  --source-index research/results/external_source_index_<YYYYMMDD>.json \
  --baseline-config data/external_baselines/first_wave_baselines.json \
  --output-json research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --output-md research/results/first_wave_baseline_readiness_<YYYYMMDD>.md
```

The readiness packets define required output fields and forbidden claim language. They are still Level 0 planning evidence until a real scene-specific run produces artifacts.

Before changing an external baseline from source-verified to attempted, validate its attempt note:

```bash
python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<method>_attempt_<YYYYMMDD>.md
```

When a note claims an output artifact, require the artifact to exist:

```bash
python3 scripts/validate_repo_attempt_note.py \
  --note research/results/<method>_attempt_<YYYYMMDD>.md \
  --require-output
```

Source-inspection notes may pass with explicit non-run warnings. Local reproduction notes must pass without relying on non-run placeholders for command, environment, input, output, metrics, or decision fields.

For first-wave GeoCalib, AnyCalib, or deep_vp attempts, also build and validate a repo-attempt packet against the readiness packet:

```bash
python3 scripts/build_repo_attempt_packet.py \
  --readiness-json research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --method <geocalib|anycalib|deep_vp> \
  --scene-id <scene> \
  --output-json research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-md research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.md

python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json
```

After a local output-producing run, the packet must pass the complete gate:

```bash
python3 scripts/validate_repo_attempt_packet.py \
  --packet research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --require-complete
```

A first-wave method cannot move to locally attempted with a Markdown note alone. The packet must match the readiness packet hash, record scene and output artifacts, fill method-specific fields, and mark all minimum output requirements satisfied.

## External Baseline Run-Plan Gate

Before installing or running GeoCalib, AnyCalib, or deep_vp, generate a plan:

```bash
python3 scripts/plan_external_baseline_run.py \
  --method <geocalib|anycalib|deep_vp> \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --plan-json research/results/<scene>_<method>_run_plan.json \
  --plan-md research/results/<scene>_<method>_run_plan.md
```

The plan is a pre-execution artifact. It does not move a method to `attempted`; it only verifies that the source, scene, frames, output directory, command path, and future validation commands are explicit.

## Comparison Readiness Gate

Before comparing external outputs, ranking methods, or using learned-baseline outputs in mentor-facing notes, build the comparison-readiness report:

```bash
python3 scripts/build_comparison_readiness_report.py \
  --scene-id <scene> \
  --scene-intake-bundle research/results/<scene>_intake_bundle.json \
  --scene-card data/scenes/<scene>.json \
  --frame-manifest data/frames/<scene>/manifest.json \
  --readiness-report research/results/<scene>_readiness_report.json \
  --handoff-packet research/results/<scene>_handoff_packet.json \
  --visual-review research/results/<scene>_visual_review_<YYYYMMDD>.md \
  --homography-points data/annotations/<scene>.json \
  --homography-results outputs/homography/<scene>_reference.json \
  --stability-result outputs/homography/<scene>_stability.json \
  --trajectory-sensitivity outputs/trajectory_sensitivity/<scene>_sensitivity.json \
  --result-summary research/results/<scene>_comparison_summary.md \
  --repo-attempt-packets research/results/<scene>_<method>_repo_attempt_packet_<YYYYMMDD>.json \
  --output-json research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --output-md research/results/<scene>_comparison_readiness_<YYYYMMDD>.md
```

Hard gate:

```bash
python3 scripts/validate_comparison_readiness_report.py \
  --report research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --require-comparison
```

This gate requires the selected external packet to use the same frame manifest as the comparison report. A blocked report is useful as a planning artifact, but it cannot support Level 5 comparison wording.

## Paper Evaluation Matrix Gate

Before paper-facing wording, table lists, figure lists, or claim summaries are finalized, build and validate the paper evaluation matrix:

```bash
python3 scripts/build_paper_evaluation_matrix.py \
  --source-index research/results/external_source_index_<YYYYMMDD>.json \
  --readiness-report research/results/first_wave_baseline_readiness_<YYYYMMDD>.json \
  --comparison-readiness research/results/<scene>_comparison_readiness_<YYYYMMDD>.json \
  --output-json research/results/paper_evaluation_matrix_<YYYYMMDD>.json \
  --output-md research/results/paper_evaluation_matrix_<YYYYMMDD>.md

python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_<YYYYMMDD>.json
```

For the current workspace, also require:

```bash
python3 scripts/validate_paper_evaluation_matrix.py \
  --matrix research/results/paper_evaluation_matrix_<YYYYMMDD>.json \
  --require-current-consistency
```

This matrix is a reporting gate. It can support a paper plan and prevent overclaiming, but it cannot upgrade empirical status without the underlying evidence gates.

## Provenance Gate

For important commands, record a manifest:

```bash
python3 scripts/record_run_manifest.py \
  --output research/run_manifests/<loop>_<command>_manifest.json \
  --command "<exact command>" \
  --exit-code <exit_code> \
  --inputs <input files> \
  --outputs <output files>
```

The manifest is required for mentor-facing or paper-facing results.

## Output Contract

Generated calibration artifacts must follow `research/output_provenance_contract.md`. If an external repository cannot emit compatible metadata directly, wrap the command with a run manifest and write a repo attempt note that records equivalent fields.

## Decision Review Checklist

Before moving to a heavier repo, answer:

1. Did the manual homography baseline run on the same frame set?
2. Does the scene card pass strict validation?
3. Does the frame manifest JSON include hashes for the frames used?
4. Are all annotations validated?
5. Are temporal drift metrics available?
6. Is there a downstream quantity to protect, such as speed or braking?
7. Does the candidate repo estimate the missing quantity, or only a nearby quantity?
8. Are its dependencies proportional to its research value?
9. Is failure logged well enough that the next person will not repeat the same setup mistake?
10. Does the repo attempt note pass `scripts/validate_repo_attempt_note.py`?
11. For first-wave methods, does the repo attempt packet pass `scripts/validate_repo_attempt_packet.py --require-complete`?
12. Does the comparison-readiness report pass `scripts/validate_comparison_readiness_report.py --require-comparison` before any method ranking?
13. Does the visual-review note pass `scripts/validate_visual_review_note.py --require-artifacts`?
14. Does the handoff packet list the correct claim ceiling and missing next artifacts?
15. Does the paper evaluation matrix allow the planned wording, tables, and figures at the current claim level?

## Claim Review Gate

Before a loop is used in mentor-facing notes, assign a claim level from `research/claim_evidence_rubric.md`.

Required fields:

```text
Claim level:
Claim wording:
Artifacts proving the claim:
Artifacts missing for the next level:
Forbidden wording:
```

If a loop cannot name its claim level, treat it as source/readiness or smoke-test evidence only.
