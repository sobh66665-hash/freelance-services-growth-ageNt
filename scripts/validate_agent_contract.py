#!/usr/bin/env python3
"""Read-only contract and CSV-template validation for the Freelance Services Growth Agent."""
from __future__ import annotations
import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = [
    "README.md",
    "docs/OPERATING_RULES.md",
    "docs/RESEARCH_PLAYBOOK.md",
    "docs/SERVICE_CATALOG.md",
    "docs/OUTREACH_TEMPLATES.md",
]
TEMPLATES = [
    "data/LEADS_TEMPLATE.csv",
    "data/CONTENT_IDEAS_TEMPLATE.csv",
    "data/WEEKLY_METRICS_TEMPLATE.csv",
]
EMAIL_RE = re.compile(r"(?i)\\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,}\\b")
PHONE_RE = re.compile(r"(?<!\\w)\\+?\\d[\\d\\s().-]{7,}\\d(?!\\w)")
PERSONAL_PROFILE_RE = re.compile(
    r"(?i)https?://(?:www\\.)?linkedin\\.com/(?:in|pub)/[^\\s,;]+"
)

def validate_csv(path: Path) -> list[str]:
    issues = []
    if not path.is_file():
        return [f"ERROR: missing template {path.name}"]
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        try:
            headers = next(reader)
        except StopIteration:
            return [f"ERROR: empty CSV template {path.name}"]
        if not headers or any(not h.strip() for h in headers):
            issues.append(f"ERROR: blank or missing header in {path.name}")
        if len(headers) != len(set(headers)):
            issues.append(f"ERROR: duplicate headers in {path.name}")
        for line_number, row in enumerate(reader, start=2):
            if len(row) != len(headers):
                issues.append(f"ERROR: {path.name}:{line_number} has {len(row)} fields; expected {len(headers)}")
    return issues

def validate_data_pii(root: Path = ROOT) -> list[str]:
    """Reject personal contact/profile data in data/ rows; header-only templates pass."""
    issues = []
    data_dir = root / "data"
    if not data_dir.exists():
        return issues
    for path in sorted(p for p in data_dir.rglob("*") if p.is_file()):
        try:
            raw = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            issues.append(f"ERROR: cannot inspect non-text data file {path.relative_to(root)}")
            continue
        if path.suffix.casefold() == ".csv":
            rows = list(csv.reader(raw.splitlines()))
            records = rows[1:] if rows else []
            for line_number, row in enumerate(records, start=2):
                value = ",".join(row)
                if EMAIL_RE.search(value):
                    issues.append(f"ERROR: personal email detected in {path.relative_to(root)}:{line_number}")
                if PHONE_RE.search(value):
                    issues.append(f"ERROR: phone number detected in {path.relative_to(root)}:{line_number}")
                if PERSONAL_PROFILE_RE.search(value):
                    issues.append(f"ERROR: personal profile URL detected in {path.relative_to(root)}:{line_number}")
        else:
            for line_number, value in enumerate(raw.splitlines(), start=1):
                if EMAIL_RE.search(value) or PHONE_RE.search(value) or PERSONAL_PROFILE_RE.search(value):
                    issues.append(f"ERROR: possible personal contact/profile data in {path.relative_to(root)}:{line_number}")
    return issues

def validate_contract(root: Path = ROOT) -> list[str]:
    issues = []
    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            issues.append(f"ERROR: required document missing: {relative}")
    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").is_file() else ""
    rules_path = root / "docs/OPERATING_RULES.md"
    rules = rules_path.read_text(encoding="utf-8") if rules_path.is_file() else ""
    checks = [
        ("README.md", readme, ["explicit approval", "draft", "unknown"]),
        ("docs/OPERATING_RULES.md", rules, ["explicit approval", "secrets", "opt-outs"]),
    ]
    for label, content, terms in checks:
        for term in terms:
            if term.casefold() not in content.casefold():
                issues.append(f"ERROR: {label} is missing required operating guardrail: {term}")
    for relative in TEMPLATES:
        issues.extend(validate_csv(root / relative))
    issues.extend(validate_data_pii(root))
    return issues

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", default="artifacts/agent-contract-report.md")
    args = parser.parse_args()
    issues = validate_contract()
    errors = [issue for issue in issues if issue.startswith("ERROR:")]
    lines = [
        "# Freelance Services Growth Agent — Contract Validation",
        "",
        f"- Result: **{'FAIL' if errors else 'PASS'}**",
        "- Scope: required documentation, evidence/approval guardrails, CSV template structure and PII guard.",
        "- Data access: repository-local files only; no prospect records are transmitted.",
        "- External actions: none; no messages, proposals, publishing, or spending.",
        "",
        "## Findings",
    ]
    lines.extend([f"- {issue}" for issue in issues] if issues else ["- No issues detected."])
    lines.append("")
    output = ROOT / args.report
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(chr(10).join(lines), encoding="utf-8")
    print(chr(10).join(lines))
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(main())
