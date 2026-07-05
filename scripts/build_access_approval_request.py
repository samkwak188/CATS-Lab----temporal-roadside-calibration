#!/usr/bin/env python3
"""Build a mentor/data-steward approval request from an access review note."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
from typing import Any

from provenance import build_provenance


FIELD_RE = re.compile(r"^([A-Za-z0-9 /._-]+):\s*(.*)$")
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build an approval request packet from a public-data access review.")
    parser.add_argument("--access-review", required=True, help="Access-review Markdown note path.")
    parser.add_argument("--candidate-scores", default="", help="Optional public-sample scores JSON path.")
    parser.add_argument("--output-json", required=True, help="Output approval request JSON path.")
    parser.add_argument("--output-md", default="", help="Optional approval request Markdown path.")
    parser.add_argument("--date", default=date.today().isoformat(), help="Packet date.")
    return parser.parse_args()


def canonical(text: str) -> str:
    return " ".join(text.strip().lower().split())


def parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            fields[match.group(1).strip()] = match.group(2).strip()
    return fields


def split_sections(text: str) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    headings = list(HEADING_RE.finditer(text))
    top_text = text[: headings[0].start()] if headings else text
    sections: dict[str, dict[str, str]] = {}
    for idx, heading in enumerate(headings):
        name = heading.group(1).strip()
        start = heading.end()
        end = headings[idx + 1].start() if idx + 1 < len(headings) else len(text)
        sections[name] = parse_fields(text[start:end])
    return parse_fields(top_text), sections


def field(
    top: dict[str, str],
    sections: dict[str, dict[str, str]],
    key: str,
    default: str = "",
) -> str:
    if "." not in key:
        return top.get(key, default)
    section, name = key.split(".", 1)
    return sections.get(section, {}).get(name, default)


def split_items(value: str) -> list[str]:
    return [item.strip() for item in re.split(r"[,;]", value) if item.strip()]


def load_access_review(path: Path) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    text = path.read_text()
    return split_sections(text)


def load_candidate_summary(path_text: str, candidate_id: str) -> dict[str, Any]:
    if not path_text:
        return {}
    path = Path(path_text)
    try:
        with path.open("r") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return {"error": f"could not read candidate scores: {path_text}"}
    candidates = data.get("ranked_candidates", []) if isinstance(data, dict) else []
    for candidate in candidates:
        if isinstance(candidate, dict) and candidate.get("source_id") == candidate_id:
            return {
                "source_id": candidate.get("source_id"),
                "ranked_decision": candidate.get("decision"),
                "raw_score": candidate.get("raw_score"),
                "readiness_score": candidate.get("readiness_score"),
                "decision_band": candidate.get("decision_band"),
                "critical_blockers": candidate.get("critical_blockers", []),
                "first_use": candidate.get("first_use"),
            }
    return {"warning": f"candidate_id not found in scores: {candidate_id}"}


def yes_no_item(
    decision_id: str,
    question: str,
    current_status: str,
    evidence: str,
    consequence_if_yes: str,
    consequence_if_no: str,
) -> dict[str, str]:
    return {
        "decision_id": decision_id,
        "question": question,
        "requested_answer": "yes / no / yes_with_conditions",
        "current_status": current_status,
        "evidence": evidence,
        "consequence_if_yes": consequence_if_yes,
        "consequence_if_no": consequence_if_no,
    }


def build_decision_items(top: dict[str, str], sections: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    return [
        yes_no_item(
            "download",
            "May this dataset be downloaded to the approved local storage path?",
            field(top, sections, "Ingestion Readiness.Download allowed now", "unknown"),
            f"Access route: {field(top, sections, 'License and Access.Access route', 'unknown')}; dataset size: {field(top, sections, 'Source Evidence.Dataset size', 'unknown')}",
            "Create storage folder outside git, download only the approved subset, and record checksum/source receipt.",
            "Do not download; keep the source at Level 0 source/access evidence.",
        ),
        yes_no_item(
            "scene_card",
            "May a strict scene card be created for a selected clip or subset?",
            field(top, sections, "Ingestion Readiness.Scene card allowed now", "unknown"),
            f"Candidate: {field(top, sections, 'Candidate name', 'unknown')}; access decision: {field(top, sections, 'Decision.Approve / conditional / reject', 'unknown')}",
            "Create `data/scenes/<scene_id>.json` and validate it with `--require-storage --strict`.",
            "No real-scene registration or calibration claims are allowed.",
        ),
        yes_no_item(
            "frame_extraction",
            "May frames be extracted for local calibration experiments?",
            field(top, sections, "Ingestion Readiness.Frame extraction allowed now", "unknown"),
            f"Derived output status: {field(top, sections, 'License and Access.Derived output status', 'unknown')}",
            "Extract the approved frame subset and record a provenance-bearing manifest with hashes.",
            "Do not create frame manifests or visual artifacts from this source.",
        ),
        yes_no_item(
            "screenshots_and_overlays",
            "May screenshots, overlays, BEV views, or annotated images be shown in mentor/professional materials?",
            field(top, sections, "License and Access.Screenshot sharing status", "unknown"),
            f"Public display field: {field(top, sections, 'Ingestion Readiness.Public display allowed now', 'unknown')}",
            "Document allowed output scope in the scene card and visual-review note.",
            "Use metrics/tables only, or keep visual artifacts private.",
        ),
        yes_no_item(
            "redistribution",
            "May raw videos, extracted frames, labels, or derived files be redistributed outside the local workspace?",
            field(top, sections, "License and Access.Redistribution status", "unknown"),
            f"License label: {field(top, sections, 'License and Access.License label', 'unknown')}; license applies to: {field(top, sections, 'License and Access.License applies to', 'unknown')}",
            "Record exact redistribution limits and allowed artifact classes.",
            "Keep raw and derived data local; publish only permitted summaries.",
        ),
        yes_no_item(
            "license_scope",
            "Does the recorded license permission apply to video data, labels, evaluation code, and derived outputs?",
            field(top, sections, "License and Access.License applies to", "unknown"),
            f"License evidence URL: {field(top, sections, 'License and Access.License evidence URL', 'unknown')}",
            "Update access review from conditional to approved only for the confirmed artifact classes.",
            "Contact the archive/data owner or restrict use to clearly permitted artifacts.",
        ),
        yes_no_item(
            "privacy",
            "Are privacy controls sufficient for public-road imagery in the intended use?",
            field(top, sections, "Privacy and Storage.Privacy review status", "unknown"),
            f"Public road video status: {field(top, sections, 'Privacy and Storage.Public road video status', 'unknown')}; personal data risk: {field(top, sections, 'Privacy and Storage.Personal data risk', 'unknown')}",
            "Record privacy status, redaction needs, and allowed display scope.",
            "Do not display imagery; keep processing local or choose another source.",
        ),
        yes_no_item(
            "storage_and_retention",
            "What storage path, retention period, and deletion plan are approved?",
            field(top, sections, "Privacy and Storage.Allowed local path", "unknown"),
            f"Storage plan: {field(top, sections, 'Privacy and Storage.Storage plan', 'unknown')}; retention plan: {field(top, sections, 'Privacy and Storage.Retention or deletion plan', 'unknown')}",
            "Update the access review and scene card with the exact approved path and retention plan.",
            "Do not download or extract frames.",
        ),
        yes_no_item(
            "citation",
            "What citation text is required in reports, slides, papers, and manifests?",
            field(top, sections, "License and Access.Required citation", "unknown"),
            f"Dataset DOI: {field(top, sections, 'Dataset DOI', 'unknown')}",
            "Add citation text to the scene card, readiness report, handoff packet, and future paper notes.",
            "Do not use the dataset in reportable work until attribution is clear.",
        ),
    ]


def approval_status(top: dict[str, str], sections: dict[str, dict[str, str]]) -> str:
    decision = field(top, sections, "Decision.Approve / conditional / reject", "").strip().lower()
    download = field(top, sections, "Ingestion Readiness.Download allowed now", "").strip().lower()
    scene_card = field(top, sections, "Ingestion Readiness.Scene card allowed now", "").strip().lower()
    frames = field(top, sections, "Ingestion Readiness.Frame extraction allowed now", "").strip().lower()
    if decision == "approve" and download in {"yes", "approved", "allowed"} and scene_card in {"yes", "approved", "allowed"} and frames in {"yes", "approved", "allowed"}:
        return "approved_for_ingestion"
    if decision == "reject":
        return "rejected"
    return "needs_decision"


def next_actions(status: str, candidate_name: str) -> list[str]:
    if status == "approved_for_ingestion":
        return [
            "Run scripts/validate_access_review_note.py with --require-approved.",
            "Create strict scene card and frame manifest.",
            "Build readiness report, handoff packet, and scene-intake bundle.",
        ]
    if status == "rejected":
        return [
            f"Do not use {candidate_name} for this project.",
            "Return to the public-sample candidate registry and choose the next candidate.",
        ]
    return [
        "Send this approval request to mentor/data steward.",
        "Record yes/no/conditional decisions in the access review.",
        "Do not download, register, extract frames, or display derived imagery until --require-approved passes.",
    ]


def render_markdown(packet: dict[str, Any]) -> str:
    lines = [
        f"# Access Approval Request: {packet['candidate']['name']}",
        "",
        f"Date: {packet['date']}",
        f"Status: {packet['approval_status']}",
        f"Access review: {packet['access_review_path']}",
        "",
        "## Source Snapshot",
        "",
        f"- Candidate ID: {packet['candidate']['id']}",
        f"- Primary source: {packet['candidate']['primary_source_url']}",
        f"- Access URL: {packet['candidate']['access_url']}",
        f"- Dataset DOI: {packet['candidate']['dataset_doi']}",
        f"- Dataset version: {packet['source_evidence']['dataset_version']}",
        f"- Dataset size: {packet['source_evidence']['dataset_size']}",
        f"- License label: {packet['license_and_access']['license_label']}",
        f"- Current access decision: {packet['current_access_decision']}",
        "",
        "## Blocking Issues",
        "",
    ]
    if packet["blocking_issues"]:
        lines.extend(f"- {item}" for item in packet["blocking_issues"])
    else:
        lines.append("- None recorded.")
    lines.extend(
        [
            "",
            "## Required Decisions",
            "",
            "| ID | Question | Current Status | Requested Answer |",
            "|---|---|---|---|",
        ]
    )
    for item in packet["approval_decisions"]:
        lines.append(
            f"| {item['decision_id']} | {item['question']} | {item['current_status']} | {item['requested_answer']} |"
        )
    lines.extend(["", "## Next Actions", ""])
    lines.extend(f"- {item}" for item in packet["next_actions"])
    lines.extend(
        [
            "",
            "## Guardrail",
            "",
            "Do not download, register a scene card, extract frames, run calibration, or publish derived imagery until the access review passes `scripts/validate_access_review_note.py --require-approved`.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    access_review_path = Path(args.access_review)
    output_json = Path(args.output_json)
    output_md = Path(args.output_md) if args.output_md else None
    top, sections = load_access_review(access_review_path)
    candidate_id = field(top, sections, "Candidate ID", "")
    candidate_name = field(top, sections, "Candidate name", candidate_id)
    candidate_summary = load_candidate_summary(args.candidate_scores, candidate_id)
    status = approval_status(top, sections)

    packet = {
        "date": args.date,
        "approval_status": status,
        "access_review_path": str(access_review_path),
        "candidate": {
            "id": candidate_id,
            "name": candidate_name,
            "primary_source_url": field(top, sections, "Primary source URL", ""),
            "access_url": field(top, sections, "Access URL", ""),
            "dataset_doi": field(top, sections, "Dataset DOI", ""),
        },
        "candidate_score_summary": candidate_summary,
        "source_evidence": {
            "official_repository_url": field(top, sections, "Source Evidence.Official repository URL", ""),
            "archive_record_url": field(top, sections, "Source Evidence.Archive record URL", ""),
            "paper_url": field(top, sections, "Source Evidence.Paper URL", ""),
            "dataset_version": field(top, sections, "Source Evidence.Dataset version", ""),
            "dataset_size": field(top, sections, "Source Evidence.Dataset size", ""),
        },
        "license_and_access": {
            "access_route": field(top, sections, "License and Access.Access route", ""),
            "license_label": field(top, sections, "License and Access.License label", ""),
            "license_applies_to": field(top, sections, "License and Access.License applies to", ""),
            "required_citation": field(top, sections, "License and Access.Required citation", ""),
            "redistribution_status": field(top, sections, "License and Access.Redistribution status", ""),
            "derived_output_status": field(top, sections, "License and Access.Derived output status", ""),
            "screenshot_sharing_status": field(top, sections, "License and Access.Screenshot sharing status", ""),
        },
        "privacy_and_storage": {
            "public_road_video_status": field(top, sections, "Privacy and Storage.Public road video status", ""),
            "personal_data_risk": field(top, sections, "Privacy and Storage.Personal data risk", ""),
            "privacy_review_status": field(top, sections, "Privacy and Storage.Privacy review status", ""),
            "storage_plan": field(top, sections, "Privacy and Storage.Storage plan", ""),
            "allowed_local_path": field(top, sections, "Privacy and Storage.Allowed local path", ""),
            "retention_or_deletion_plan": field(top, sections, "Privacy and Storage.Retention or deletion plan", ""),
        },
        "current_access_decision": field(top, sections, "Decision.Approve / conditional / reject", ""),
        "blocking_issues": split_items(field(top, sections, "Decision.Blocking issues", "")),
        "approval_decisions": build_decision_items(top, sections),
        "next_actions": next_actions(status, candidate_name),
        "provenance": build_provenance(
            script_path=__file__,
            inputs=[access_review_path] + ([args.candidate_scores] if args.candidate_scores else []),
            declared_outputs=[output_json] + ([output_md] if output_md else []),
            extra={"approval_status": status, "candidate_id": candidate_id},
        ),
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w") as f:
        json.dump(packet, f, indent=2)
    if output_md:
        output_md.parent.mkdir(parents=True, exist_ok=True)
        output_md.write_text(render_markdown(packet))

    print(f"Wrote access approval request JSON: {output_json}")
    if output_md:
        print(f"Wrote access approval request Markdown: {output_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
