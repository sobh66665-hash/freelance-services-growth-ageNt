import tempfile
import unittest
from pathlib import Path
from scripts.validate_agent_contract import validate_csv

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

if __name__ == "__main__":
    unittest.main()
