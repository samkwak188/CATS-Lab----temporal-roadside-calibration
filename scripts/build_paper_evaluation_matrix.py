#!/usr/bin/env python3
"""Build a paper-facing evaluation matrix from the current research gates."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance, file_record


DEFAULT_SOURCE_INDEX = "research/results/external_source_index_20260705.json"
DEFAULT_READINESS = "research/results/first_wave_baseline_readiness_20260705.json"
DEFAULT_COMPARISON = "research/results/roundabouthd_candidate_scene_comparison_readiness_20260705.json"
DEFAULT_RUBRIC = "research/claim_evidence_rubric.md"
DEFAULT_BENCHMARK = "research/benchmark_protocol.md"
DEFAULT_METHOD_MATRIX = "research/method_matrix.md"
DEFAULT_EVIDENCE_LEDGER = "research/evidence_ledger.md"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a paper-facing evaluation matrix.")
    parser.add_argument("--source-index", default=DEFAULT_SOURCE_INDEX, help="External source-index JSON.")
    parser.add_argument("--readiness-report", default=DEFAULT_READINESS, help="First-wave readiness JSON.")
    parser.add_argument("--comparison-readiness", default=DEFAULT_COMPARISON, help="Comparison-readiness JSON.")
    parser.add_argument("--claim-rubric", default=DEFAULT_RUBRIC, help="Claim evidence rubric Markdown.")
    parser.add_argument("--benchmark-protocol", default=DEFAULT_BENCHMARK, help="Benchmark protocol Markdown.")
    parser.add_argument("--method-matrix", default=DEFAULT_METHOD_MATRIX, help="Method matrix Markdown.")
    parser.add_argument("--evidence-ledger", default=DEFAULT_EVIDENCE_LEDGER, help="Evidence ledger Markdown.")
    parser.add_argument("--output-json", required=True, help="Output matrix JSON.")
    parser.add_argument("--output-md", default="", help="Optional Markdown output.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Report date.")
    return parser.parse_args()


def load_json_object(path: Path) -> dict[str, Any] | None:
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def source_status(path: str) -> dict[str, Any]:
    data = load_json_object(Path(path))
    if not data:
        return {"status": "blocked", "summary": "Source index is missing or unreadable.", "source_count": 0}
    return {
        "status": "ready" if data.get("validation_status") == "ready" else "blocked",
        "summary": f"Source index validation status is {data.get('validation_status')}.",
        "source_count": data.get("summary", {}).get("source_count", 0),
        "first_wave_sources": data.get("summary", {}).get("first_wave_sources", []),
    }


def readiness_status(path: str) -> dict[str, Any]:
    data = load_json_object(Path(path))
    if not data:
        return {"status": "blocked", "summary": "First-wave readiness report is missing or unreadable."}
    packets = data.get("packets", [])
    execution_statuses = []
    if isinstance(packets, list):
        execution_statuses = [packet.get("execution_status") for packet in packets if isinstance(packet, dict)]
    return {
        "status": "ready" if data.get("packet_status") == "ready" else "blocked",
        "summary": f"First-wave readiness packet status is {data.get('packet_status')}.",
        "method_order": data.get("method_order", []),
        "execution_statuses": execution_statuses,
    }


def comparison_status(path: str) -> dict[str, Any]:
    data = load_json_object(Path(path))
    if not data:
        return {"status": "blocked", "summary": "Comparison-readiness report is missing or unreadable."}
    status = data.get("comparison_status")
    return {
        "status": "ready" if status == "ready_for_method_comparison" else "blocked",
        "summary": f"Comparison-readiness status is {status}.",
        "comparison_status": status,
        "claim_level": data.get("claim_policy", {}).get("claim_level"),
    }


def current_workspace_status(args: argparse.Namespace) -> dict[str, Any]:
    source = source_status(args.source_index)
    readiness = readiness_status(args.readiness_report)
    comparison = comparison_status(args.comparison_readiness)
    level_0_ready = source["status"] == "ready"
    level_1_ready = all(
        Path(path).exists()
        for path in [
            "scripts/run_regression_checks.py",
            "outputs/homography/template_homography.json",
            "outputs/homography/template_synthetic_drift_stability.json",
            "outputs/trajectory_sensitivity/template_synthetic_trajectory_sensitivity.json",
        ]
    )
    max_level = 1 if level_0_ready and level_1_ready else (0 if level_0_ready else -1)
    return {
        "source_index": source,
        "first_wave_readiness": readiness,
        "comparison_readiness": comparison,
        "maximum_reportable_claim_level": max_level,
        "maximum_reportable_claim_wording": (
            "Source-backed planning and local tooling/synthetic-fixture readiness only."
            if max_level >= 1
            else "Source/readiness only."
        ),
        "empirical_real_scene_claims_allowed": False,
    }


def row(
    level: int,
    name: str,
    allowed: str,
    required_artifacts: list[str],
    required_tables: list[str],
    required_figures: list[str],
    required_metrics: list[str],
    validators: list[str],
    sources: list[str],
    forbidden: str,
    current_status: str,
    blocked_reason: str,
) -> dict[str, Any]:
    return {
        "claim_level": level,
        "claim_name": name,
        "paper_section": section_for_level(level),
        "allowed_wording": allowed,
        "required_artifacts": required_artifacts,
        "required_tables": required_tables,
        "required_figures_or_plots": required_figures,
        "required_metrics": required_metrics,
        "validators_or_gates": validators,
        "primary_source_anchors": sources,
        "forbidden_wording": forbidden,
        "current_status": current_status,
        "blocked_reason": blocked_reason,
    }


def section_for_level(level: int) -> str:
    sections = {
        0: "Related Work and Source Selection",
        1: "Reproducibility Infrastructure",
        2: "Data and Scene Registration",
        3: "Single-Frame Geometry Baselines",
        4: "Temporal Stability Evaluation",
        5: "Learned Baseline Comparison",
        6: "Traffic Analytics Utility",
        7: "Research Contribution Evaluation",
        8: "AV-like Behavior Inference",
    }
    return sections[level]


def build_rows(status: dict[str, Any]) -> list[dict[str, Any]]:
    level_0_status = "ready" if status["maximum_reportable_claim_level"] >= 0 else "blocked"
    level_1_status = "ready" if status["maximum_reportable_claim_level"] >= 1 else "blocked"
    return [
        row(
            0,
            "Source/readiness",
            "Primary sources and candidate baselines have been inspected and organized for future execution.",
            ["evidence ledger", "external source index", "annotated bibliography", "method matrix"],
            ["source inventory table", "baseline decision table", "dataset access table"],
            ["source-decision flow diagram"],
            ["source count", "first-wave baseline order", "blocked-source count"],
            ["scripts/build_external_source_index.py"],
            ["OpenCV calib3d docs", "GeoCalib repo/paper", "AnyCalib repo/paper", "deep_vp repo/paper", "RoundaboutHD archive"],
            "Do not claim local reproduction, calibration quality, or empirical traffic results.",
            level_0_status,
            "" if level_0_status == "ready" else "source index is not ready",
        ),
        row(
            1,
            "Local smoke test",
            "Local tools run on templates and synthetic fixtures with provenance and regression coverage.",
            ["synthetic homography outputs", "synthetic drift outputs", "trajectory sensitivity fixture", "run manifests"],
            ["tool coverage table", "synthetic output inventory", "regression manifest table"],
            ["synthetic drift plot", "trajectory sensitivity bar chart"],
            ["reprojection error", "anchor displacement", "position/speed sensitivity"],
            ["scripts/run_regression_checks.py", "python3 -m py_compile", "rg hygiene scan"],
            ["OpenCV homography docs", "calibration uncertainty reference"],
            "Do not claim real-scene calibration or learned-method performance.",
            level_1_status,
            "" if level_1_status == "ready" else "local smoke-test fixtures are incomplete",
        ),
        row(
            2,
            "Scene ingestion",
            "A real or approved scene is registered and reproducible.",
            ["approved access review", "strict scene card", "raw video checksum", "frame manifest with hashes", "scene intake bundle"],
            ["scene metadata table", "frame extraction table", "license/privacy table"],
            ["sample frame contact sheet only if allowed by access review"],
            ["frame count", "resolution", "fps", "checksum verification"],
            ["scripts/validate_access_review_note.py --require-approved", "scripts/validate_scene_card.py --require-storage --strict", "scripts/validate_scene_intake_bundle.py --require-handoff"],
            ["RoundaboutHD archive", "dataset license/access sources"],
            "Do not claim geometry, speed, or learned baseline results.",
            "blocked",
            "no approved real scene or strict scene card exists",
        ),
        row(
            3,
            "Single-frame geometry",
            "One frame has a validated road-plane geometry estimate.",
            ["homography annotations", "homography JSON", "visual review note", "run manifest"],
            ["control-point table", "homography metric table", "visual review decision table"],
            ["source frame overlay", "BEV or warped road-plane figure"],
            ["mean reprojection error", "max reprojection error", "near/far field qualitative decision"],
            ["scripts/validate_homography_points.py --require-image", "scripts/compute_homography.py", "scripts/validate_visual_review_note.py --require-artifacts"],
            ["OpenCV homography docs", "road-geometry sensitivity references"],
            "Do not claim temporal stability, metric speed, or automatic robustness.",
            "blocked",
            "no real frame annotations or visual review exist",
        ),
        row(
            4,
            "Temporal stability",
            "Geometry stability or drift behavior is measured over frames or clips.",
            ["two or more comparable homography/candidate outputs", "stability JSON", "visual review update", "run manifest"],
            ["drift summary table", "per-anchor displacement table", "failure-mode table"],
            ["anchor drift plot", "frame-to-frame drift plot"],
            ["mean displacement", "p95 displacement", "max displacement", "consecutive drift"],
            ["scripts/score_homography_stability.py", "scripts/validate_visual_review_note.py --require-artifacts"],
            ["surveillance drift/recalibration references", "calibration uncertainty reference"],
            "Do not claim downstream feature stability or method superiority.",
            "blocked",
            "no real time-separated geometry outputs exist",
        ),
        row(
            5,
            "Learned baseline comparison",
            "External method outputs are fairly compared against local controls on the same frame manifest.",
            ["completed repo-attempt packet", "external output JSON", "comparison-readiness report", "comparison summary"],
            ["method comparison table", "assumption/output-schema table", "runtime and setup-risk table"],
            ["intrinsics/gravity/VP comparison plot", "same-frame qualitative panel"],
            ["output availability", "runtime", "same-frame gate status", "comparison-readiness status"],
            ["scripts/validate_repo_attempt_packet.py --require-complete", "scripts/validate_comparison_readiness_report.py --require-comparison"],
            ["GeoCalib repo/paper", "AnyCalib repo/paper", "deep_vp repo/paper"],
            "Do not claim superiority, reproduction quality, metric traffic analytics, or full calibration.",
            "blocked",
            status["comparison_readiness"].get("summary", "comparison readiness is not ready"),
        ),
        row(
            6,
            "Metric traffic analytics",
            "Calibrated trajectories support credible speed, acceleration, lane, TTC, THW, or braking features.",
            ["metric scale evidence", "tracks", "trajectory sensitivity JSON", "ground truth or measured-distance validation"],
            ["traffic-feature table", "sensitivity table", "ground-truth comparison table"],
            ["speed profile plot", "TTC/THW stability plot", "trajectory overlay"],
            ["speed RMSE", "position RMSE", "TTC/THW deltas", "braking feature error"],
            ["scripts/analyze_trajectory_sensitivity.py", "comparison-readiness hard gate"],
            ["camera-to-satellite braking paper", "traffic analytics references"],
            "Do not claim physically meaningful speed from arbitrary units.",
            "blocked",
            "no metric scale, real tracks, or validation target exists",
        ),
        row(
            7,
            "Research contribution",
            "The project improves or clarifies the state of practice under controlled comparison.",
            ["complete baseline comparison", "ablation study", "cross-scene or ground-truth-like validation", "failure analysis"],
            ["ablation table", "cross-scene generalization table", "failure taxonomy table"],
            ["method architecture diagram", "ablation trend plot", "failure-case panel"],
            ["primary metric improvement", "stability improvement", "downstream utility improvement", "confidence/failure detection"],
            ["all lower-level gates", "paper review checklist"],
            ["first-wave baselines", "traffic VP references", "multimodal dataset references"],
            "Do not claim novelty from infrastructure alone.",
            "blocked",
            "no real comparison or proposed method evaluation exists",
        ),
        row(
            8,
            "AV-like behavior inference",
            "Behavior resembles an AV policy or target style under a validated proxy task.",
            ["calibrated trajectories", "labels or controlled simulation", "feature stability evidence", "bias/confound analysis"],
            ["classification table", "feature-stability table", "bias/confound table"],
            ["ROC or precision-recall plot", "calibration curve", "feature attribution plot"],
            ["AUROC", "F1", "calibration error", "cross-site generalization"],
            ["all lower-level gates", "label/simulation audit"],
            ["IRL/GAIL references", "AV-like behavior source references"],
            "Do not claim autonomous-vehicle identity without labels or fleet metadata.",
            "blocked",
            "no labels, simulation, or real world-coordinate tracks exist",
        ),
    ]


def build_report(args: argparse.Namespace) -> dict[str, Any]:
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None
    status = current_workspace_status(args)
    rows = build_rows(status)
    inputs = [
        args.source_index,
        args.readiness_report,
        args.comparison_readiness,
        args.claim_rubric,
        args.benchmark_protocol,
        args.method_matrix,
        args.evidence_ledger,
    ]
    return {
        "date": args.date,
        "matrix_type": "paper_evaluation_matrix",
        "matrix_status": "ready_for_planning",
        "maximum_reportable_claim_level": status["maximum_reportable_claim_level"],
        "maximum_reportable_claim_wording": status["maximum_reportable_claim_wording"],
        "empirical_real_scene_claims_allowed": status["empirical_real_scene_claims_allowed"],
        "current_workspace_status": status,
        "claim_level_rows": rows,
        "paper_assembly_order": [
            "source selection and claim boundaries",
            "reproducibility and tooling",
            "scene registration",
            "local geometry control",
            "temporal stability",
            "learned baseline comparison",
            "traffic analytics utility",
            "research contribution",
            "AV-like behavior only if labels or simulation exist",
        ],
        "validation_commands": [
            f"python3 scripts/validate_paper_evaluation_matrix.py --matrix {args.output_json}",
            f"python3 scripts/validate_paper_evaluation_matrix.py --matrix {args.output_json} --require-current-consistency",
        ],
        "files": {
            "source_index": file_record(args.source_index),
            "readiness_report": file_record(args.readiness_report),
            "comparison_readiness": file_record(args.comparison_readiness),
            "claim_rubric": file_record(args.claim_rubric),
            "benchmark_protocol": file_record(args.benchmark_protocol),
            "method_matrix": file_record(args.method_matrix),
            "evidence_ledger": file_record(args.evidence_ledger),
        },
        "provenance": build_provenance(
            script_path=__file__,
            inputs=inputs,
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"matrix_type": "paper_evaluation_matrix"},
        ),
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Paper Evaluation Matrix",
        "",
        f"Date: {report['date']}",
        f"Matrix status: {report['matrix_status']}",
        f"Maximum reportable claim level: {report['maximum_reportable_claim_level']}",
        f"Maximum reportable wording: {report['maximum_reportable_claim_wording']}",
        f"Empirical real-scene claims allowed: {str(report['empirical_real_scene_claims_allowed']).lower()}",
        "",
        "## Claim-Level Matrix",
        "",
        "| Level | Claim | Current Status | Paper Section | Required Tables | Required Figures/Plots |",
        "|---:|---|---|---|---|---|",
    ]
    for item in report["claim_level_rows"]:
        lines.append(
            f"| {item['claim_level']} | {item['claim_name']} | {item['current_status']} | "
            f"{item['paper_section']} | {'; '.join(item['required_tables'])} | "
            f"{'; '.join(item['required_figures_or_plots'])} |"
        )
    for item in report["claim_level_rows"]:
        lines.extend(
            [
                "",
                f"## Level {item['claim_level']}: {item['claim_name']}",
                "",
                f"- Allowed wording: {item['allowed_wording']}",
                f"- Forbidden wording: {item['forbidden_wording']}",
                f"- Current status: {item['current_status']}",
                f"- Blocked reason: {item['blocked_reason'] or 'not blocked'}",
                "",
                "Required artifacts:",
            ]
        )
        lines.extend(f"- {artifact}" for artifact in item["required_artifacts"])
        lines.extend(["", "Required metrics:"])
        lines.extend(f"- {metric}" for metric in item["required_metrics"])
        lines.extend(["", "Validators or gates:"])
        lines.extend(f"- {validator}" for validator in item["validators_or_gates"])
    lines.extend(["", "## Validation Commands", "", "```bash", *report["validation_commands"], "```", ""])
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    report = build_report(args)
    output_json = Path(args.output_json)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(report, f, indent=2)
    if args.output_md:
        output_md = Path(args.output_md)
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(report))
    print(f"Wrote paper evaluation matrix: {output_json}")
    if args.output_md:
        print(f"Wrote paper evaluation matrix Markdown: {args.output_md}")
    print(f"Maximum reportable claim level: {report['maximum_reportable_claim_level']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
