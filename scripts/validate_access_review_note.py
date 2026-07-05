#!/usr/bin/env python3
"""Validate a public-data access, license, and privacy review note."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys


TOP_LEVEL_FIELDS = [
    "Date",
    "Reviewer role",
    "Candidate ID",
    "Candidate name",
    "Primary source URL",
    "Access URL",
    "Dataset DOI",
    "Claim level",
    "Claim wording",
    "Forbidden wording",
]

SECTION_FIELDS = {
    "Source Evidence": [
        "Candidate registry path",
        "Intake decision path",
        "Official repository URL",
        "Archive record URL",
        "Paper URL",
        "Dataset version",
        "Dataset size",
    ],
    "License and Access": [
        "Access route",
        "License label",
        "License evidence URL",
        "License applies to",
        "Required citation",
        "Redistribution status",
        "Derived output status",
        "Screenshot sharing status",
        "Contact or approval needed",
    ],
    "Privacy and Storage": [
        "Public road video status",
        "Personal data risk",
        "Privacy review status",
        "Storage plan",
        "Allowed local path",
        "Retention or deletion plan",
    ],
    "Ingestion Readiness": [
        "Download allowed now",
        "Scene card allowed now",
        "Frame extraction allowed now",
        "Public display allowed now",
        "Maximum claim before scene card",
    ],
    "Decision": [
        "Approve / conditional / reject",
        "Blocking issues",
        "Required follow-up",
        "Reviewer signoff",
    ],
}

REQUIRED_SECTIONS = [
    "Source Evidence",
    "License and Access",
    "Privacy and Storage",
    "Ingestion Readiness",
    "Decision",
]

FIELD_RE = re.compile(r"^([A-Za-z0-9 /._-]+):\s*(.*)$")
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
TITLE_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
HARD_PLACEHOLDERS = {"", "todo", "tbd", "replace_me", "fill_me"}
SOFT_PLACEHOLDERS = {
    "unknown",
    "none",
    "not_applicable",
    "not applicable",
    "not_available",
    "not available",
    "not_reviewed",
    "not reviewed",
    "pending",
}

LOCAL_PATH_FIELDS = {
    "Source Evidence.Candidate registry path",
    "Source Evidence.Intake decision path",
}

URL_FIELDS = {
    "Primary source URL",
    "Access URL",
    "Source Evidence.Official repository URL",
    "Source Evidence.Archive record URL",
    "Source Evidence.Paper URL",
    "License and Access.License evidence URL",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a public-data access review Markdown note.")
    parser.add_argument("--note", required=True, help="Access-review note path.")
    parser.add_argument(
        "--require-approved",
        action="store_true",
        help="Require the review decision to be approve and ingestion fields to allow use.",
    )
    return parser.parse_args()


def canonical(text: str) -> str:
    return " ".join(text.strip().lower().split())


def is_hard_placeholder(value: str) -> bool:
    stripped = value.strip()
    if not stripped:
        return True
    lowered = stripped.lower()
    if lowered in HARD_PLACEHOLDERS:
        return True
    return bool(re.fullmatch(r"<[^>]+>", stripped))


def is_soft_placeholder(value: str) -> bool:
    return value.strip().lower() in SOFT_PLACEHOLDERS


def parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in text.splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            fields[canonical(match.group(1))] = match.group(2).strip()
    return fields


def split_sections(text: str) -> tuple[str, dict[str, str], list[str]]:
    headings = list(HEADING_RE.finditer(text))
    top = text[: headings[0].start()] if headings else text
    sections: dict[str, str] = {}
    duplicates: list[str] = []
    for idx, heading in enumerate(headings):
        name = heading.group(1).strip()
        key = canonical(name)
        start = heading.end()
        end = headings[idx + 1].start() if idx + 1 < len(headings) else len(text)
        if key in sections:
            duplicates.append(name)
        sections[key] = text[start:end].strip()
    return top, sections, duplicates


def validate_title(text: str, errors: list[str]) -> None:
    title = TITLE_RE.search(text)
    if title is None:
        errors.append("missing top-level Markdown title")
        return
    lowered = title.group(1).lower()
    if "access" not in lowered or "review" not in lowered:
        errors.append("top-level title must describe an access review")


def field_value(
    fields: dict[str, str],
    name: str,
    errors: list[str],
    warnings: list[str],
    context: str,
) -> str | None:
    value = fields.get(canonical(name))
    if value is None:
        errors.append(f"{context}: missing field: {name}")
        return None
    if is_hard_placeholder(value):
        errors.append(f"{context}: field has no concrete value: {name}")
    elif is_soft_placeholder(value):
        warnings.append(f"{context}: field records unavailable or pending status: {name}={value}")
    return value


def validate_sections(sections: dict[str, str], duplicates: list[str], errors: list[str]) -> None:
    for section in REQUIRED_SECTIONS:
        if canonical(section) not in sections:
            errors.append(f"missing required section: {section}")
    for section in duplicates:
        errors.append(f"duplicate section: {section}")


def validate_required_fields(
    top: str,
    sections: dict[str, str],
    errors: list[str],
    warnings: list[str],
) -> dict[str, str]:
    observed: dict[str, str] = {}
    top_fields = parse_fields(top)
    for field in TOP_LEVEL_FIELDS:
        value = field_value(top_fields, field, errors, warnings, "Top level")
        if value is not None:
            observed[field] = value

    for section, fields in SECTION_FIELDS.items():
        section_text = sections.get(canonical(section), "")
        section_fields = parse_fields(section_text)
        for field in fields:
            value = field_value(section_fields, field, errors, warnings, section)
            if value is not None:
                observed[f"{section}.{field}"] = value
    return observed


def validate_claim_level(value: str | None, errors: list[str]) -> None:
    if value is None or is_hard_placeholder(value) or is_soft_placeholder(value):
        return
    try:
        level = int(value)
    except ValueError:
        errors.append("Claim level must be an integer from 0 to 8")
        return
    if level < 0 or level > 8:
        errors.append("Claim level must be an integer from 0 to 8")


def validate_urls(observed: dict[str, str], errors: list[str], warnings: list[str]) -> None:
    for field in sorted(URL_FIELDS):
        value = observed.get(field)
        if value is None or is_hard_placeholder(value):
            continue
        if is_soft_placeholder(value):
            warnings.append(f"URL field is explicitly unavailable: {field}={value}")
            continue
        if not value.startswith("https://") and value != "internal_lab_source":
            errors.append(f"{field} must start with https:// or be internal_lab_source")


def validate_local_paths(observed: dict[str, str], errors: list[str], warnings: list[str]) -> None:
    for field in sorted(LOCAL_PATH_FIELDS):
        value = observed.get(field)
        if value is None or is_hard_placeholder(value):
            continue
        if is_soft_placeholder(value):
            warnings.append(f"local path field is explicitly unavailable: {field}={value}")
            continue
        for path_text in [part.strip() for part in value.split(",") if part.strip()]:
            if not Path(path_text).exists():
                errors.append(f"local path does not exist: {field}={path_text}")


def validate_decision(observed: dict[str, str], require_approved: bool, errors: list[str]) -> None:
    decision = observed.get("Decision.Approve / conditional / reject")
    if decision and not is_hard_placeholder(decision) and not is_soft_placeholder(decision):
        lowered = decision.strip().lower()
        if lowered not in {"approve", "conditional", "reject"}:
            errors.append("Decision.Approve / conditional / reject must be approve, conditional, or reject")
        if require_approved and lowered != "approve":
            errors.append("--require-approved requires decision=approve")

    signoff = observed.get("Decision.Reviewer signoff")
    if signoff and signoff.strip().lower() in {"unsigned", "no", "false"}:
        errors.append("Decision.Reviewer signoff must be affirmative or a reviewer name")

    if require_approved:
        required_yes_fields = [
            "Ingestion Readiness.Download allowed now",
            "Ingestion Readiness.Scene card allowed now",
            "Ingestion Readiness.Frame extraction allowed now",
        ]
        for field in required_yes_fields:
            value = observed.get(field, "")
            if value.strip().lower() not in {"yes", "approved", "allowed"}:
                errors.append(f"--require-approved requires {field} to be yes/approved/allowed")


def validate_forbidden_wording(text: str, forbidden: str | None, errors: list[str]) -> None:
    if forbidden is None or is_hard_placeholder(forbidden) or is_soft_placeholder(forbidden):
        return
    searchable_lines = [
        line
        for line in text.splitlines()
        if not line.lower().startswith("forbidden wording:")
    ]
    searchable = "\n".join(searchable_lines).lower()
    if forbidden.lower() in searchable:
        errors.append("Forbidden wording appears outside the Forbidden wording field")


def main() -> int:
    args = parse_args()
    note_path = Path(args.note)
    try:
        text = note_path.read_text()
    except OSError as exc:
        print(f"ERROR: could not read {note_path}: {exc}", file=sys.stderr)
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    validate_title(text, errors)
    top, sections, duplicates = split_sections(text)
    validate_sections(sections, duplicates, errors)
    observed = validate_required_fields(top, sections, errors, warnings)
    validate_claim_level(observed.get("Claim level"), errors)
    validate_urls(observed, errors, warnings)
    validate_local_paths(observed, errors, warnings)
    validate_decision(observed, args.require_approved, errors)
    validate_forbidden_wording(text, observed.get("Forbidden wording"), errors)

    for warning in warnings:
        print(f"WARNING: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Access review note is valid: {note_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
