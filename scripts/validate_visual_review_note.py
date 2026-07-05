#!/usr/bin/env python3
"""Validate a visual-review note for calibration artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys


TOP_LEVEL_FIELDS = [
    "Date",
    "Reviewer role",
    "Scene ID",
    "Claim level",
    "Claim wording",
    "Related readiness report",
    "Related calibration output",
    "Related visual artifact",
    "Forbidden wording",
]

SECTION_FIELDS = {
    "Inputs": [
        "Scene card path",
        "Frame manifest JSON path",
        "Calibration output path",
        "Visual artifact path",
        "Homography/stability/sensitivity path",
        "External baseline output path",
    ],
    "Geometry Review": [
        "Source-frame road points plausible",
        "BEV road layout plausible",
        "Near-field alignment",
        "Far-field alignment",
        "Horizon/gravity plausible",
        "Distortion/cropping/resizing noted",
        "Non-planar road risk noted",
    ],
    "Traffic Review": [
        "Vehicle contact points plausible",
        "Track overlay plausible",
        "Lane or curb alignment plausible",
        "Occlusion/weather/lighting issues noted",
    ],
    "Quantitative Cross-Checks": [
        "Reprojection error reviewed",
        "Drift metrics reviewed",
        "Trajectory sensitivity reviewed",
        "Metric scale status",
    ],
    "Decision": [
        "Accept / revise / reject",
        "Allowed claim level",
        "Failure modes",
        "Required follow-up",
        "Reviewer signoff",
    ],
}

REQUIRED_SECTIONS = [
    "Inputs",
    "Geometry Review",
    "Traffic Review",
    "Quantitative Cross-Checks",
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
}
PATH_FIELDS = {
    "Related readiness report",
    "Related calibration output",
    "Related visual artifact",
    "Inputs.Scene card path",
    "Inputs.Frame manifest JSON path",
    "Inputs.Calibration output path",
    "Inputs.Visual artifact path",
    "Inputs.Homography/stability/sensitivity path",
    "Inputs.External baseline output path",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a calibration visual-review Markdown note.")
    parser.add_argument("--note", required=True, help="Visual-review note path.")
    parser.add_argument(
        "--require-artifacts",
        action="store_true",
        help="Require concrete path fields to exist unless explicitly unavailable.",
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
    if "visual" not in lowered or "review" not in lowered:
        errors.append("top-level title must describe a visual review")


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
        warnings.append(f"{context}: field is explicitly unavailable or not reviewed: {name}={value}")
    return value


def validate_sections(sections: dict[str, str], duplicates: list[str], errors: list[str]) -> None:
    for section in REQUIRED_SECTIONS:
        if canonical(section) not in sections:
            errors.append(f"missing required section: {section}")
    for section in duplicates:
        errors.append(f"duplicate section: {section}")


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


def validate_decision_values(observed: dict[str, str], errors: list[str]) -> None:
    decision = observed.get("Decision.Accept / revise / reject")
    if decision and not is_hard_placeholder(decision) and not is_soft_placeholder(decision):
        if decision.strip().lower() not in {"accept", "revise", "reject"}:
            errors.append("Decision.Accept / revise / reject must be accept, revise, or reject")
    signoff = observed.get("Decision.Reviewer signoff")
    if signoff and signoff.strip().lower() in {"unsigned", "no", "false"}:
        errors.append("Decision.Reviewer signoff must be affirmative or a reviewer name")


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


def validate_paths(observed: dict[str, str], require_artifacts: bool, errors: list[str], warnings: list[str]) -> None:
    if not require_artifacts:
        return
    for field in sorted(PATH_FIELDS):
        value = observed.get(field)
        if value is None or is_hard_placeholder(value):
            continue
        if is_soft_placeholder(value):
            warnings.append(f"--require-artifacts allows explicit unavailable path: {field}={value}")
            continue
        for item in [part.strip() for part in value.split(",") if part.strip()]:
            if not Path(item).exists():
                errors.append(f"--require-artifacts path does not exist: {field}={item}")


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
    validate_decision_values(observed, errors)
    validate_forbidden_wording(text, observed.get("Forbidden wording"), errors)
    validate_paths(observed, args.require_artifacts, errors, warnings)

    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {note_path}")
    print(f"Scene ID: {observed.get('Scene ID')}")
    print(f"Decision: {observed.get('Decision.Accept / revise / reject')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
