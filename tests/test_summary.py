import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from shutil import copytree
from unittest.mock import patch

from web_growth_guard.cli import main
from web_growth_guard.core import audit, compare
from web_growth_guard.discovery import discover
from web_growth_guard.marketing import growth_audit, read_growth_policy
from web_growth_guard.summary import render_summary
from test_discovery import Fixture, POLICY

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class SummaryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.baseline = self.root / "baseline.json"

    def invoke(self, *args, status=0):
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
            code = main([*args, "--baseline", str(self.baseline)])
        self.assertEqual(code, status, err.getvalue())
        if status == 1:
            self.assertIn("Check rejected", err.getvalue())
            self.assertEqual(out.getvalue(), "")
        return out.getvalue()

    def test_static_json_unchanged_and_markdown_decisions(self):
        root = copytree(EXAMPLES / "demo", self.root / "demo")
        page = root / "pages/vi.html"
        clean = audit(root)
        self.baseline.write_text(json.dumps(clean))
        args = ("gate", "--root", str(root))
        default = self.invoke(*args)
        self.assertEqual(default, self.invoke(*args, "--format", "json"))
        self.assertEqual(json.loads(default), compare(clean, clean))
        md = (*args, "--format", "markdown")
        text = self.invoke(*md)
        self.assertEqual(text, self.invoke(*md))
        for value in ("CLEAR", "2/2", clean["scope_sha256"], json.loads(default)["current_digest"]):
            self.assertIn(value, text)
        page.write_text(page.read_text().replace('name="description"', 'name="other"'))
        warning = self.invoke(*md, status=3)
        for value in ("REVIEW", "DESCRIPTION_MISSING_OR_AMBIGUOUS", "https://example.invalid/vi/", "warning"):
            self.assertIn(value, warning)
        page.unlink()
        block = self.invoke(*md, status=2)
        for value in ("BLOCK", "1/2", "HTML_UNVERIFIABLE", "INCOMPLETE_COVERAGE"):
            self.assertIn(value, block)
        self.baseline.write_text(json.dumps(audit(root)))
        old = self.invoke(*md, status=2)
        self.assertIn("New or changed findings (0)", old)
        self.assertIn("Other current blockers", old)
        self.assertIn("HTML_UNVERIFIABLE", old)
        self.baseline.write_text("{}")
        self.invoke(*md, status=1)

    def test_growth_landings_and_regressions(self):
        root = copytree(EXAMPLES / "growth", self.root / "growth")
        baseline = growth_audit(root, read_growth_policy(root, "growth.json"))
        self.baseline.write_text(json.dumps(baseline))
        args = ("growth-gate", "--root", str(root), "--format", "markdown")
        text = self.invoke(*args)
        self.assertIn("Landings checked** 2/2", text)
        self.assertIn(baseline["scope_sha256"], text)
        page = root / "pages/vi.html"
        page.write_text(page.read_text().replace("/vi/join/", "/vi/other/"))
        self.assertIn("LANDING_CTA_MISSING", self.invoke(*args, status=2))

    def test_live_gate_uses_collector_once_and_rejects_injected_baselines(self):
        path = self.root / "policy.json"
        path.write_text(json.dumps(POLICY))
        args = ("live-gate", "--policy", str(path), "--format", "markdown")
        self.baseline.write_text(json.dumps(discover(POLICY, Fixture())))
        with patch("web_growth_guard.discovery.Collector") as collector:
            self.invoke(*args, status=1)
            collector.assert_not_called()
        # Exercise public-mode validation without real network requests.
        with patch("web_growth_guard.discovery.Collector", return_value=Fixture()):
            self.baseline.write_text(json.dumps(discover(POLICY)))
        fixture = Fixture(b"User-agent: WebGrowthGuard\nDisallow: /vi/\n")
        with patch("web_growth_guard.discovery.Collector", return_value=fixture) as collector:
            text = self.invoke(*args, status=2)
            collector.assert_called_once()
        for value in ("live-gate", "1/2", "ROBOTS_TOOL_DISALLOWED", "INCOMPLETE_LIVE_COVERAGE"):
            self.assertIn(value, text)
        self.assertEqual(fixture.calls.count("/robots.txt"), 1)

    def test_table_is_bounded_and_escapes_untrusted_values(self):
        clean = audit(EXAMPLES / "demo")
        result = compare(clean, clean)
        result["added"] = [{"code": "TEST", "url": f"https://example.invalid/{n:02}/|\n`<b>@user" + "a"*400,
                            "severity": "warning", "detail": "never print"} for n in reversed(range(30))]
        first = render_summary("gate", clean, result)
        result["added"].reverse()
        self.assertEqual(first, render_summary("gate", clean, result))
        self.assertEqual(first.count("| `TEST`"), 25)
        self.assertIn("5 more", first)
        self.assertIn("%7C%0A%60%3Cb%3E%40user", first)
        for raw in ("<b>", "@user", "never print", "a"*321):
            self.assertNotIn(raw, first)
