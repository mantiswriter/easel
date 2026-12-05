"""PDF quote checking: the built-in PDF reader and evidence/check.py on a tiny local PDF (tests/fixtures/pdf)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "evidence"))

import check  # noqa: E402
from lib import pdftext  # noqa: E402

TINY = (HERE / "fixtures" / "pdf" / "tiny.pdf").read_bytes()


class TestPdfText(unittest.TestCase):
    def test_builtin_reader(self):
        t = pdftext._Reader(TINY).text()
        self.assertIn("Free test service (sample)", t)
        self.assertIn("Caps cost at $ per sup-", t)  # read through the font's ToUnicode map
        self.assertIn("ply for a month", t)

    def test_not_a_pdf(self):
        self.assertEqual(pdftext.pdf_text(b"<html>hi</html>"), (None, None))

    def test_quote_matching(self):
        # The built-in reader's text: pypdf or pdftotext, when installed, lay out this hand-made fixture's
        # positioned glyphs differently, and this test is about the matching rules, not the extractor.
        text = check.norm(pdftext._Reader(TINY).text())
        self.assertTrue(check.quote_in("Call the office line", text, True))
        self.assertTrue(check.quote_in("per supply for a month", text, True))  # line-break hyphen joined
        self.assertFalse(check.quote_in("per supply for a year", text, True))
        self.assertTrue(check.quote_in("cannot exceed $35 per 30-day supply", "cannot exceed $35 per 30 - day supply", True))
        self.assertFalse(check.quote_in("30-day", "30 - day", False))  # HTML pages stay exact


class TestCheckPdf(unittest.TestCase):
    def run_check(self, raw, quote):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "claims.jsonl"
            f.write_text(json.dumps({"field": "notes", "value": "x", "quote": quote, "url": "https://example.org/a.pdf"}) + "\n")
            with mock.patch.object(check, "http_get", return_value=raw), \
                    mock.patch.object(check, "robots_ok", return_value=True), mock.patch.object(check.time, "sleep"):
                check.main(["--file", str(f)])
            return json.loads(f.read_text())["check"]

    def test_pdf_claim_found_and_recorded(self):
        c = self.run_check(TINY, "Free test service (sample)")
        self.assertTrue(c["quote_found"])
        self.assertTrue(c["is_pdf"])
        self.assertEqual(len(c["page_sha256"]), 64)

    def test_unreadable_pdf_is_never_passed(self):
        with mock.patch.object(check, "pdf_text", return_value=(None, None)):
            c = self.run_check(TINY, "Free test service (sample)")
        self.assertFalse(c["quote_found"])
        self.assertTrue(c["pdf_unreadable"])


if __name__ == "__main__":
    unittest.main()
