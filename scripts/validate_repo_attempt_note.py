#!/usr/bin/env python3
"""Validate an external-repository attempt note."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys


TOP_LEVEL_FIELDS = [
    "Date",
    "Owner role",
    "Repo URL",
    "Commit hash / tag",
    "Paper",
    "Evidence ledger ID",
    "Claim level",
    "Claim wording",
    "Artifacts missing for next claim level",
    "Forbidden wording",
]

SECTION_FIELDS = {
    "Environment": [
        "OS",
        "Python",
        "CUDA/GPU",
        "Install command",
        "Package versions",
        "Checkpoint/model source",
        "Checkpoint/model hash",
    ],
    "Input": [
        "Scene ID",
        "Scene card path",
        "Scene card validation command/result",
        "Frame manifest JSON path",
        "Frame paths",
        "Image dimensions",
        "Preprocessing",
    ],
    "Output": [
        "Output path",
        "Output schema",
        "Runtime",
        "Exit code",
        "Stdout/stderr path or summary",
    ],
    "Metrics": [
        "Intrinsic output",
        "Gravity/horizon output",
        "VP output",
        "Homography/pose output",
        "Uncertainty/confidence",
        "Visual output",
    ],
    "Decision": [
        "Success / failure",
        "Failure mode",
        "Next action",
        "Keep / defer / discard",
    ],
}

REQUIRED_SECTIONS = ["Environment", "Input", "Command", "Output", "Metrics", "Decision"]
FIELD_RE = re.compile(r"^([A-Za-z0-9 /._-]+):\s*(.*)$")
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
TITLE_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
FENCED_BLOCK_RE = re.compile(r"```([A-Za-z0-9_-]*)\n(.*?)```", re.DOTALL)
HARD_PLACEHOLDERS = {"", "todo", "tbd", "replace_me", "fill_me"}
SOFT_PLACEHOLDERS = {
    "unknown",
    "none",
    "not_applicable",
    "not applicable",
    "not_run",
    "not run",
    "blocked",
    "deferred",
    "not_available",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate a repo-attempt Markdown note.")
    parser.add_argument("--note", required=True, help="Attempt note path.")
    parser.add_argument(
        "--require-output",
        action="store_true",
        help="Require the Output path field to point to an existing local artifact.",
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
    lowered = value.strip().lower()
    return lowered in SOFT_PLACEHOLDERS or lowered.startswith("not_")


def strip_fenced_blocks(text: str) -> str:
    lines: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return "\n".join(lines)


def parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in strip_fenced_blocks(text).splitlines():
        match = FIELD_RE.match(line.strip())
        if match:
            fields[canonical(match.group(1))] = match.group(2).strip()
    return fields


def split_sections(text: str) -> tuple[str, dict[str, str], list[str]]:
    headings = list(HEADING_RE.finditer(text))
    top = text[: headings[0].start()] if headings else text
    sections: dict[str, str] = {}
    duplicate_sections: list[str] = []

    for idx, heading in enumerate(headings):
        section_name = heading.group(1).strip()
        section_key = canonical(section_name)
        start = heading.end()
        end = headings[idx + 1].start() if idx + 1 < len(headings) else len(text)
        if section_key in sections:
            duplicate_sections.append(section_name)
        sections[section_key] = text[start:end].strip()

    return top, sections, duplicate_sections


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
        warnings.append(f"{context}: field records a non-run or unavailable state: {name}={value}")
    return value


def validate_title(text: str, errors: list[str]) -> None:
    title = TITLE_RE.search(text)
    if title is None:
        errors.append("missing top-level Markdown title")
        return
    if "attempt" not in title.group(1).lower():
        errors.append("top-level title must describe an attempt")


def validate_command(command_section: str, errors: list[str], warnings: list[str]) -> None:
    match = FENCED_BLOCK_RE.search(command_section)
    if match is None:
        errors.append("Command: missing fenced bash command block")
        return
    language = match.group(1).strip().lower()
    command = match.group(2).strip()
    if language != "bash":
        errors.append("Command: fenced command block must use bash")
    if is_hard_placeholder(command) or re.search(r"<[^>]+>", command):
        errors.append("Command: command block still contains a template placeholder")
    elif is_soft_placeholder(command):
        warnings.append("Command: command block records a non-run or unavailable state")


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


def validate_repo_url(value: str | None, errors: list[str]) -> None:
    if value is None or is_hard_placeholder(value) or is_soft_placeholder(value):
        return
    if not value.startswith("https://"):
        errors.append("Repo URL must start with https://")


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


def validate_required_sections(
    sections: dict[str, str],
    duplicates: list[str],
    errors: list[str],
) -> None:
    for section in REQUIRED_SECTIONS:
        if canonical(section) not in sections:
            errors.append(f"missing required section: {section}")
    for section in duplicates:
        errors.append(f"duplicate section: {section}")


def validate_output_path(value: str | None, require_output: bool, errors: list[str]) -> None:
    if not require_output:
        return
    if value is None or is_hard_placeholder(value) or is_soft_placeholder(value):
        errors.append("--require-output requires a concrete Output path")
        return
    path = Path(value)
    if not path.exists():
        errors.append(f"--require-output path does not exist: {value}")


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
    validate_required_sections(sections, duplicates, errors)
    observed = validate_required_fields(top, sections, errors, warnings)

    command_section = sections.get(canonical("Command"))
    if command_section is not None:
        validate_command(command_section, errors, warnings)

    validate_claim_level(observed.get("Claim level"), errors)
    validate_repo_url(observed.get("Repo URL"), errors)
    validate_forbidden_wording(text, observed.get("Forbidden wording"), errors)
    validate_output_path(observed.get("Output.Output path"), args.require_output, errors)

    for warning in warnings:
        print(f"WARNING: {warning}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {note_path}")
    print(f"Claim level: {observed.get('Claim level')}")
    print(f"Repo URL: {observed.get('Repo URL')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
