#!/usr/bin/env python3
"""Read-only contract and CSV-template validation for the Freelance Services Growth Agent."""
from __future__ import annotations
import argparse
import csv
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

def validate_csv(path: Path) -> list[str]:
    issues = []
    if not path.is_file():
        return [f"ERROR: missing template {path.relative_to(ROOT)}"]
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        try:
            headers = next(reader)
        except StopIteration:
            return [f"ERROR: empty CSV template {path.relative_to(ROOT)}"]
        if not headers or any(not h.strip() for h in headers):
            issues.append(f"ERROR: blank or missing header in {path.relative_to(ROOT)}")
        if len(headers) != len(set(headers)):
            issues.append(f"ERROR: duplicate headers in {path.relative_to(ROOT)}")
        for line_number, row in enumerate(reader, start=2):
            if len(row) != len(headers):
                issues.append(f"ERROR: {path.relative_to(ROOT)}:{line_number} has {len(row)} fields; expected {len(headers)}")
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
        "- Scope: required documentation, evidence/approval guardrails, and CSV template structure.",
        "- Data access: template files only; no prospect records are transmitted.",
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
