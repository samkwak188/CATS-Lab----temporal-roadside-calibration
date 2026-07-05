#!/usr/bin/env python3
"""Build a structured external-source index for the calibration research plan."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance, file_record


REQUIRED_TOP_FIELDS = ["version", "checked_date", "scope", "sources"]
REQUIRED_SOURCE_FIELDS = [
    "id",
    "name",
    "category",
    "source_types",
    "primary_urls",
    "venue_or_context",
    "verified_observations",
    "project_use",
    "claim_boundary",
    "preconditions",
    "setup_risk",
    "data_access_risk",
    "evidence_strength",
    "decision",
]
RISK_SCORES = {"low": 3, "medium": 2, "medium_high": 1, "high": 0, "unknown": 0}
EVIDENCE_SCORES = {"low": 1, "medium": 2, "high": 3}
DECISION_ORDER = {
    "run_first_after_real_frames": 0,
    "run_second_after_geocalib": 1,
    "run_preview_after_intrinsics_baselines": 2,
    "use_if_map_alignment_exists": 3,
    "blocked_until_access_approval": 4,
    "defer_until_line_branch": 5,
    "defer_to_multimodal_branch": 6,
    "watch_and_defer": 7,
    "watchlist_only": 8,
    "use_as_validation_warning": 9,
    "track_not_first_wave": 10,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build an external source evidence index.")
    parser.add_argument(
        "--registry",
        default="data/external_sources/calibration_source_registry.json",
        help="Source registry JSON path.",
    )
    parser.add_argument("--output-json", required=True, help="Output source-index JSON path.")
    parser.add_argument("--output-md", default="", help="Optional source-index Markdown path.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Report date.")
    return parser.parse_args()


def load_json_object(path: Path) -> dict[str, Any]:
    with path.open("r") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return data


def validate_registry(registry: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    for field in REQUIRED_TOP_FIELDS:
        if field not in registry:
            errors.append(f"missing top-level field: {field}")
    sources = registry.get("sources")
    if not isinstance(sources, list) or not sources:
        errors.append("sources must be a non-empty list")
        return errors, warnings

    ids: set[str] = set()
    for idx, source in enumerate(sources):
        label = f"sources[{idx}]"
        if not isinstance(source, dict):
            errors.append(f"{label} must be an object")
            continue
        source_id = source.get("id")
        if not isinstance(source_id, str) or not source_id:
            errors.append(f"{label}: id must be a non-empty string")
            source_id = label
        if source_id in ids:
            errors.append(f"duplicate source id: {source_id}")
        ids.add(str(source_id))
        for field in REQUIRED_SOURCE_FIELDS:
            if field not in source:
                errors.append(f"{source_id}: missing field: {field}")
        for list_field in ["source_types", "primary_urls", "verified_observations", "preconditions"]:
            value = source.get(list_field)
            if not isinstance(value, list) or not value:
                errors.append(f"{source_id}: {list_field} must be a non-empty list")
            elif any(not isinstance(item, str) or not item.strip() for item in value):
                errors.append(f"{source_id}: {list_field} must contain non-empty strings")
        for url in source.get("primary_urls", []):
            if isinstance(url, str) and not url.startswith("https://"):
                errors.append(f"{source_id}: primary URL must start with https://: {url}")
        setup_risk = source.get("setup_risk")
        data_access_risk = source.get("data_access_risk")
        evidence_strength = source.get("evidence_strength")
        if setup_risk not in RISK_SCORES:
            errors.append(f"{source_id}: unknown setup_risk: {setup_risk}")
        if data_access_risk not in RISK_SCORES:
            errors.append(f"{source_id}: unknown data_access_risk: {data_access_risk}")
        if evidence_strength not in EVIDENCE_SCORES:
            errors.append(f"{source_id}: unknown evidence_strength: {evidence_strength}")
        if source.get("decision") not in DECISION_ORDER:
            warnings.append(f"{source_id}: decision is not in known order map: {source.get('decision')}")
    return errors, warnings


def readiness_score(source: dict[str, Any]) -> int:
    evidence = EVIDENCE_SCORES.get(str(source.get("evidence_strength")), 0)
    setup = RISK_SCORES.get(str(source.get("setup_risk")), 0)
    data = RISK_SCORES.get(str(source.get("data_access_risk")), 0)
    code_bonus = 1 if "github_repo" in source.get("source_types", []) else 0
    return evidence * 4 + setup * 2 + data + code_bonus


def source_record(source: dict[str, Any]) -> dict[str, Any]:
    record = dict(source)
    record["readiness_score"] = readiness_score(source)
    record["first_url"] = source["primary_urls"][0]
    record["source_count"] = len(source["primary_urls"])
    return record


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    decision_counts = Counter(record["decision"] for record in records)
    category_counts = Counter(record["category"] for record in records)
    type_counts: Counter[str] = Counter()
    for record in records:
        type_counts.update(record["source_types"])
    first_wave = [
        record["id"]
        for record in records
        if record["decision"]
        in {
            "run_first_after_real_frames",
            "run_second_after_geocalib",
            "run_preview_after_intrinsics_baselines",
        }
    ]
    blocked = [record["id"] for record in records if "blocked" in record["decision"]]
    return {
        "source_count": len(records),
        "decision_counts": dict(sorted(decision_counts.items())),
        "category_counts": dict(sorted(category_counts.items())),
        "source_type_counts": dict(sorted(type_counts.items())),
        "first_wave_sources": first_wave,
        "currently_blocked_sources": blocked,
        "highest_readiness": [
            {"id": record["id"], "name": record["name"], "score": record["readiness_score"]}
            for record in sorted(records, key=lambda item: (-item["readiness_score"], item["id"]))[:5]
        ],
    }


def grouped_by_decision(records: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        grouped[record["decision"]].append(record)
    return {
        decision: sorted(items, key=lambda item: (-item["readiness_score"], item["id"]))
        for decision, items in sorted(
            grouped.items(),
            key=lambda item: (DECISION_ORDER.get(item[0], 999), item[0]),
        )
    }


def build_index(args: argparse.Namespace, registry: dict[str, Any], errors: list[str], warnings: list[str]) -> dict[str, Any]:
    raw_sources = registry.get("sources", [])
    records = [source_record(source) for source in raw_sources if isinstance(source, dict) and "id" in source]
    records = sorted(
        records,
        key=lambda item: (
            DECISION_ORDER.get(str(item.get("decision")), 999),
            -item["readiness_score"],
            item["id"],
        ),
    )
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None
    return {
        "date": args.date,
        "registry_version": registry.get("version"),
        "registry_checked_date": registry.get("checked_date"),
        "scope": registry.get("scope"),
        "validation_status": "blocked" if errors else "ready",
        "validation_errors": errors,
        "validation_warnings": warnings,
        "summary": summarize(records),
        "records": records,
        "decision_groups": grouped_by_decision(records),
        "claim_policy": {
            "source_index_claim_level": 0,
            "source_index_claim": "External source evidence and planning only; no local reproduction or empirical calibration is proven by this index.",
            "required_before_method_claim": [
                "approved scene intake bundle",
                "local command execution",
                "run manifest",
                "validated repo attempt note",
                "artifact-specific visual or numeric review",
            ],
        },
        "registry_file": file_record(args.registry),
        "provenance": build_provenance(
            script_path=__file__,
            inputs=[args.registry],
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"validation_status": "blocked" if errors else "ready"},
        ),
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# External Source Evidence Index",
        "",
        f"Date: {report['date']}",
        f"Registry version: {report['registry_version']}",
        f"Registry checked date: {report['registry_checked_date']}",
        f"Validation status: {report['validation_status']}",
        "",
        "## Scope",
        "",
        str(report["scope"]),
        "",
        "## Summary",
        "",
        f"- Sources indexed: {report['summary']['source_count']}",
        f"- First-wave sources: {', '.join(report['summary']['first_wave_sources'])}",
        f"- Currently blocked sources: {', '.join(report['summary']['currently_blocked_sources']) or 'none'}",
        "",
        "## Highest Readiness",
        "",
        "| Source | Score |",
        "|---|---:|",
    ]
    for item in report["summary"]["highest_readiness"]:
        lines.append(f"| {item['name']} | {item['score']} |")
    lines.extend(
        [
            "",
            "## Decision Bands",
            "",
        ]
    )
    for decision, records in report["decision_groups"].items():
        lines.extend([f"### {decision}", "", "| Source | Category | Score | Risk | Project Use |", "|---|---|---:|---|---|"])
        for record in records:
            risk = f"setup={record['setup_risk']}; data={record['data_access_risk']}"
            lines.append(
                f"| {record['name']} | {record['category']} | {record['readiness_score']} | "
                f"{risk} | {record['project_use']} |"
            )
        lines.append("")

    lines.extend(["## Source Records", ""])
    for record in report["records"]:
        lines.extend(
            [
                f"### {record['name']}",
                "",
                f"- ID: {record['id']}",
                f"- Venue/context: {record['venue_or_context']}",
                f"- Decision: {record['decision']}",
                f"- Claim boundary: {record['claim_boundary']}",
                f"- Preconditions: {', '.join(record['preconditions'])}",
                f"- Sources: {', '.join(record['primary_urls'])}",
                "- Verified observations:",
            ]
        )
        lines.extend(f"  - {observation}" for observation in record["verified_observations"])
        lines.append("")

    lines.extend(
        [
            "## Claim Policy",
            "",
            report["claim_policy"]["source_index_claim"],
            "",
            "Before method claims, require:",
        ]
    )
    lines.extend(f"- {item}" for item in report["claim_policy"]["required_before_method_claim"])
    if report["validation_errors"]:
        lines.extend(["", "## Validation Errors", ""])
        lines.extend(f"- {item}" for item in report["validation_errors"])
    if report["validation_warnings"]:
        lines.extend(["", "## Validation Warnings", ""])
        lines.extend(f"- {item}" for item in report["validation_warnings"])
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    registry_path = Path(args.registry)
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None

    try:
        registry = load_json_object(registry_path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: could not load registry: {exc}", file=sys.stderr)
        return 2

    errors, warnings = validate_registry(registry)
    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    report = build_index(args, registry, errors, warnings)

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(report, f, indent=2)
    if output_md:
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(report))

    print(f"Wrote external source index: {output_json}")
    if output_md:
        print(f"Wrote external source Markdown: {output_md}")
    print(f"Validation status: {report['validation_status']}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
