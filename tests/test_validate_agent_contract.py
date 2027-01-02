import tempfile
import unittest
from pathlib import Path
from scripts.validate_agent_contract import validate_csv, validate_data_pii\nfrom scripts.weekly_data_summary import summarize_data, render_report

class ContractValidationTests(unittest.TestCase):
    def test_rejects_duplicate_headers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "template.csv"
            path.write_text("id,name,id\n", encoding="utf-8")
            self.assertTrue(any("duplicate headers" in issue for issue in validate_csv(path)))

    def test_rejects_inconsistent_row_width(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "template.csv"
            path.write_text("id,name\n1\n", encoding="utf-8")
            self.assertTrue(any("expected 2" in issue for issue in validate_csv(path)))

    def test_accepts_valid_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "template.csv"
            path.write_text("id,name\n", encoding="utf-8")
            self.assertEqual(validate_csv(path), [])

    def test_header_only_data_templates_pass_pii_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            data.mkdir()
            (data / "leads.csv").write_text("Organization,Email,Phone,Source_URL\n", encoding="utf-8")
            self.assertEqual(validate_data_pii(Path(tmp)), [])

    def test_weekly_summary_counts_leads_drafts_metrics_and_missing_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            data.mkdir()
            (data / "LEADS.csv").write_text(
                "Organization,Source_URL,Date_Checked\\nA,https://example.com,2027-01-02\\nB,,\\n",
                encoding="utf-8",
            )
            (data / "CONTENT_IDEAS.csv").write_text(
                "Title,Status,Approval_Status\\nDraft,DRAFT,PENDING\\nDone,PUBLISHED,APPROVED\\n",
                encoding="utf-8",
            )
            (data / "WEEKLY_METRICS.csv").write_text("Week_Start,Leads\\n2027-01-01,2\\n", encoding="utf-8")
            result = summarize_data(Path(tmp))
            self.assertEqual(result["leads"], 2)
            self.assertEqual(result["drafts_not_yet_approved"], 1)
            self.assertEqual(result["weekly_metric_rows"], 1)
            self.assertEqual(result["rows_missing_source_url_or_date"], 1)
            self.assertIn("Draft rows not yet approved", render_report(result))

    def test_detects_email_phone_and_personal_profile_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            data.mkdir()
            (data / "leads.csv").write_text(
                "Organization,Contact,Source_URL\n"
                "Example,person@example.com,https://linkedin.com/in/person\n"
                "Example 2,+1 415 555 0198,https://example.com\n",
                encoding="utf-8",
            )
            issues = validate_data_pii(Path(tmp))
            self.assertTrue(any("email" in item for item in issues))
            self.assertTrue(any("phone" in item for item in issues))
            self.assertTrue(any("profile URL" in item for item in issues))

if __name__ == "__main__":
    unittest.main()
