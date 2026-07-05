# Loop 1I Claim-Evidence and Risk Register

Date: 2026-07-05  
Status: claim discipline and risk analysis loop  
Primary artifact: `research/claim_evidence_rubric.md`

## Loop Summary

Loop 1I turns the research workspace from "many useful artifacts" into a claim-controlled research system. The project can now distinguish:

- source inspection
- local synthetic smoke tests
- real scene ingestion
- single-frame geometry
- temporal geometry stability
- learned baseline comparison
- metric traffic analytics
- AV-like behavior inference

This matters because camera calibration research is easy to overstate. A method that estimates focal length does not automatically estimate road-plane homography. A homography that maps one frame does not automatically support speed. Behavior similarity does not identify an autonomous vehicle.

## Claim Boundary Findings

| Boundary | Finding | Operational Rule |
|---|---|---|
| Intrinsics vs road-plane transform | GeoCalib and AnyCalib are valuable but partial for traffic analytics. | Pair learned intrinsic/gravity evidence with homography, VP, map, or pose evidence. |
| Reprojection vs downstream utility | Low reprojection error does not prove speed, braking, TTC, or THW stability. | Run temporal drift and trajectory sensitivity before downstream claims. |
| Synthetic vs real | Synthetic perturbations validate software and metrics, not real-world calibration. | Keep synthetic outputs below real scene claim levels. |
| Metric vs arbitrary units | Homography world units are only metric when scale is measured or map-aligned. | Do not report m/s, acceleration, or braking severity without scale. |
| AV-like vs AV identity | AV identity requires labels, fleet metadata, or controlled simulation. | Use AV-like behavior language until labels exist. |
| Challenge trends vs ground truth | AI City 2026 is useful for trend tracking, not calibration validation by default. | Cite it for evaluation trends only unless a track provides calibration data. |

## Research Risk Priorities

| Priority | Risk | Current Status | Next Reduction |
|---:|---|---|---|
| 1 | no real fixed-roadside footage | unresolved | acquire lab footage or approved public sample |
| 2 | no metric scale | unresolved | ask for measured distances, map/satellite alignment, speed ground truth, or calibration files |
| 3 | no AV labels | unresolved | ask whether known AVs appear; otherwise use proxy behavior only |
| 4 | deep baselines not run | blocked by no frame set and install approval | prepare repo attempt notes after frames exist |
| 5 | detector/tracker effects absent | not yet modeled | start with manual short tracks, then add detector/tracker notes |
| 6 | benchmark leakage/data split risks | known general risk | document splits before benchmark claims |

## Required Evidence For The Next Real Scene

The first real scene must produce these artifacts before any mentor-facing result:

```text
data/scenes/<scene>.json
data/frames/<scene>/manifest.json
data/annotations/<scene>_points.json
outputs/homography/<scene>_reference.json
outputs/homography/<scene>_stability.json
outputs/trajectory_sensitivity/<scene>_sensitivity.json
research/results/<scene>_analysis.md
research/run_manifests/<loop>_<scene>_manifest.json
```

## Suggested First Real Claim

The first claim should be deliberately narrow:

```text
For one fixed roadside scene, the local workflow can register the data, compute a manual road-plane homography, measure temporal drift, and quantify how calibration changes affect projected trajectory features.
```

This is stronger than a vague "camera calibrated" claim and weaker than a research contribution. It is the correct next rung.

## Suggested First Research Contribution Claim

Only after real data and baselines exist, a possible contribution claim is:

```text
Temporal roadside calibration should be evaluated through downstream feature stability. In our tested scenes, methods that appear similar by reprojection error can differ in speed, braking, TTC/THW, or trajectory sensitivity.
```

This claim is aligned with the current scaffold, the synthetic sensitivity loop, and the literature that connects calibration error to downstream system performance.

