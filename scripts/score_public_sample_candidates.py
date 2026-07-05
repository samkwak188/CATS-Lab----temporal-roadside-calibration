#!/usr/bin/env python3
"""Score public-sample candidates for the next calibration scene intake."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys
from typing import Any

from provenance import build_provenance


REQUIRED_CANDIDATE_FIELDS = [
    "source_id",
    "name",
    "primary_url",
    "source_type",
    "fixed_roadside_video",
    "calibration_or_geometry",
    "metric_scale_or_world_coordinates",
    "speed_ground_truth",
    "tracks_or_boxes",
    "access_friction",
    "storage_risk",
    "license_status",
    "privacy_risk",
    "approval_needed",
    "expected_claim_ceiling",
    "first_use",
    "decision",
    "evidence_notes",
    "blocking_questions",
]

SCORED_FIELDS = [
    "fixed_roadside_video",
    "calibration_or_geometry",
    "metric_scale_or_world_coordinates",
    "speed_ground_truth",
    "tracks_or_boxes",
    "access_friction",
    "storage_risk",
    "license_status",
    "privacy_risk",
]

BLOCKER_PENALTIES = {
    "license review": 2,
    "access approval": 2,
    "storage plan": 2,
    "not direct fixed-video candidate": 3,
    "no calibration or geometry": 3,
    "no metric scale or world coordinates": 2,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Score and rank public/sample dataset candidates.")
    parser.add_argument("--candidates", required=True, help="Candidate registry JSON path.")
    parser.add_argument("--output-json", required=True, help="Ranked output JSON path.")
    parser.add_argument("--output-md", default="", help="Optional ranked Markdown output path.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Decision date.")
    return parser.parse_args()


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("candidate registry must be a JSON object")
    return data


def validate_registry(registry: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, dict[str, int]], list[str]]:
    errors: list[str] = []
    candidates = registry.get("candidates")
    scoring = registry.get("scoring")
    if not isinstance(candidates, list) or not candidates:
        errors.append("registry must contain a non-empty candidates list")
        candidates = []
    if not isinstance(scoring, dict) or not isinstance(scoring.get("fields"), dict):
        errors.append("registry must contain scoring.fields")
        scoring_fields: dict[str, dict[str, int]] = {}
    else:
        scoring_fields = scoring["fields"]

    for field in SCORED_FIELDS:
        if field not in scoring_fields or not isinstance(scoring_fields[field], dict):
            errors.append(f"scoring.fields missing map for {field}")

    seen_ids: set[str] = set()
    valid_candidates: list[dict[str, Any]] = []
    for idx, candidate in enumerate(candidates):
        label = f"candidate[{idx}]"
        if not isinstance(candidate, dict):
            errors.append(f"{label} must be an object")
            continue
        source_id = str(candidate.get("source_id", label))
        if source_id in seen_ids:
            errors.append(f"{source_id}: duplicate source_id")
        seen_ids.add(source_id)

        for field in REQUIRED_CANDIDATE_FIELDS:
            if field not in candidate:
                errors.append(f"{source_id}: missing required field {field}")
        if not isinstance(candidate.get("blocking_questions", []), list):
            errors.append(f"{source_id}: blocking_questions must be a list")

        for field in SCORED_FIELDS:
            if field not in candidate or field not in scoring_fields:
                continue
            value = candidate[field]
            if value not in scoring_fields[field]:
                errors.append(f"{source_id}: unsupported value {value!r} for {field}")

        valid_candidates.append(candidate)

    return valid_candidates, scoring_fields, errors


def decision_band(raw_score: int) -> str:
    if raw_score >= 15:
        return "first_choice"
    if raw_score >= 11:
        return "strong_candidate"
    if raw_score >= 8:
        return "conditional_candidate"
    return "defer"


def critical_blockers(candidate: dict[str, Any]) -> list[str]:
    blockers: list[str] = []
    if candidate.get("license_status") != "clear_research":
        blockers.append("license review")
    if candidate.get("access_friction") in {"high", "registration"}:
        blockers.append("access approval")
    if candidate.get("storage_risk") == "high":
        blockers.append("storage plan")
    if candidate.get("fixed_roadside_video") != "yes":
        blockers.append("not direct fixed-video candidate")
    if candidate.get("calibration_or_geometry") in {"no", "unknown"}:
        blockers.append("no calibration or geometry")
    if candidate.get("metric_scale_or_world_coordinates") in {"no", "unknown"}:
        blockers.append("no metric scale or world coordinates")
    return blockers


def score_candidate(candidate: dict[str, Any], scoring_fields: dict[str, dict[str, int]]) -> dict[str, Any]:
    score_breakdown: dict[str, int] = {}
    raw_score = 0
    for field in SCORED_FIELDS:
        field_score = scoring_fields[field][candidate[field]]
        score_breakdown[field] = field_score
        raw_score += field_score

    blockers = critical_blockers(candidate)
    penalty = sum(BLOCKER_PENALTIES[blocker] for blocker in blockers)
    readiness_score = raw_score - penalty
    return {
        "source_id": candidate["source_id"],
        "name": candidate["name"],
        "primary_url": candidate["primary_url"],
        "source_type": candidate["source_type"],
        "decision": candidate["decision"],
        "raw_score": raw_score,
        "readiness_score": readiness_score,
        "score_breakdown": score_breakdown,
        "decision_band": decision_band(raw_score),
        "critical_blockers": blockers,
        "approval_needed": candidate["approval_needed"],
        "expected_claim_ceiling": candidate["expected_claim_ceiling"],
        "first_use": candidate["first_use"],
        "evidence_notes": candidate["evidence_notes"],
        "blocking_questions": candidate["blocking_questions"],
        "raw_fields": {field: candidate[field] for field in SCORED_FIELDS},
    }


def sort_key(candidate: dict[str, Any]) -> tuple[int, int, int, str]:
    return (
        -candidate["readiness_score"],
        len(candidate["critical_blockers"]),
        -candidate["raw_score"],
        candidate["source_id"],
    )


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Public Sample Intake Decision",
        "",
        f"Date: {report['date']}",
        f"Registry: {report['registry_path']}",
        "",
        "## Ranked Candidates",
        "",
        "| Rank | Source | Decision | Raw | Readiness | Band | Blockers | First Use |",
        "|---:|---|---|---:|---:|---|---|---|",
    ]
    for idx, candidate in enumerate(report["ranked_candidates"], start=1):
        blockers = ", ".join(candidate["critical_blockers"]) if candidate["critical_blockers"] else "none"
        lines.append(
            "| "
            f"{idx} | {candidate['name']} | {candidate['decision']} | "
            f"{candidate['raw_score']} | {candidate['readiness_score']} | "
            f"{candidate['decision_band']} | {blockers} | {candidate['first_use']} |"
        )

    lines.extend(
        [
            "",
            "## Recommendation",
            "",
            report["recommendation"],
            "",
            "## Scoring Note",
            "",
            "Raw score estimates validation value. Readiness score subtracts penalties for unresolved license, access, storage, direct-video, calibration, and metric-scale blockers.",
            "",
        ]
    )
    return "\n".join(lines)


def build_recommendation(ranked: list[dict[str, Any]]) -> str:
    public_candidates = [candidate for candidate in ranked if candidate["source_id"] != "lab_roadside_video"]
    no_blocker = [candidate for candidate in public_candidates if not candidate["critical_blockers"]]
    if no_blocker:
        first = no_blocker[0]
        return f"Use {first['name']} first after registering a scene card."
    if public_candidates:
        first = public_candidates[0]
        blockers = ", ".join(first["critical_blockers"])
        return (
            f"Use {first['name']} as the first public fallback only after resolving: {blockers}. "
            "Keep lab footage as priority 0 if it becomes available with access terms."
        )
    return "No public candidate is currently available; resolve lab-footage access or add more candidates."


def main() -> int:
    args = parse_args()
    registry_path = Path(args.candidates)
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None

    try:
        registry = load_json(registry_path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: could not read candidate registry: {exc}", file=sys.stderr)
        return 2

    candidates, scoring_fields, errors = validate_registry(registry)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    ranked = [score_candidate(candidate, scoring_fields) for candidate in candidates]
    ranked.sort(key=sort_key)
    report = {
        "date": args.date,
        "registry_path": str(registry_path),
        "registry_version": registry.get("version"),
        "candidate_count": len(ranked),
        "recommendation": build_recommendation(ranked),
        "ranked_candidates": ranked,
        "scoring_note": registry.get("scoring", {}).get("description", ""),
        "provenance": build_provenance(
            script_path=__file__,
            inputs=[registry_path],
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"candidate_count": len(ranked)},
        ),
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(report, f, indent=2)
    if output_md:
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(report))

    print(f"Wrote public sample candidate scores: {output_json}")
    if output_md:
        print(f"Wrote public sample candidate decision memo: {output_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
