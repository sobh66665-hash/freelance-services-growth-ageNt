#!/usr/bin/env python3
"""Summarize local CSV hygiene for the weekly job summary. No network or writes."""
from __future__ import annotations
import csv
import os
from pathlib import Path

def _rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader)

def summarize_data(root: Path):
    data_dir = root / "data"
    files = sorted(data_dir.glob("*.csv")) if data_dir.exists() else []
    leads = 0
    drafts_not_approved = 0
    weekly_metric_rows = 0
    missing_source_or_date = 0
    for path in files:
        rows = _rows(path)
        name = path.name.casefold()
        if "lead" in name and "template" not in name:
            leads += len(rows)
            for row in rows:
                if not (row.get("Source_URL") or "").strip() or not (row.get("Date_Checked") or "").strip():
                    missing_source_or_date += 1
        if "content" in name or "draft" in name:
            for row in rows:
                approval = (row.get("Approval_Status") or "").strip().casefold()
                status = (row.get("Status") or "").strip().casefold()
                if approval not in {"approved", "approved_for_publication", "published"} and status != "published":
                    drafts_not_approved += 1
        if "weekly" in name and "metric" in name:
            weekly_metric_rows += len(rows)
    return {
        "csv_files": len(files),
        "leads": leads,
        "drafts_not_yet_approved": drafts_not_approved,
        "weekly_metric_rows": weekly_metric_rows,
        "rows_missing_source_url_or_date": missing_source_or_date,
    }

def render_report(summary):
    lines = [
        "# Freelance Services Growth Agent — Weekly Data Summary",
        "",
        "Read-only local CSV summary. No messages, publishing, proposals, or external calls.",
        "",
        "| Measure | Count |",
        "|---|---:|",
        f"| CSV files inspected | {summary['csv_files']} |",
        f"| Lead rows (non-template files) | {summary['leads']} |",
        f"| Draft rows not yet approved | {summary['drafts_not_yet_approved']} |",
        f"| Weekly metric rows | {summary['weekly_metric_rows']} |",
        f"| Lead rows missing source URL or date | {summary['rows_missing_source_url_or_date']} |",
        "",
    ]
    return "\n".join(lines)

def main():
    report = render_report(summarize_data(Path(__file__).resolve().parents[1]))
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as handle:
            handle.write(report)
    print(report, end="")

if __name__ == "__main__":
    main()
