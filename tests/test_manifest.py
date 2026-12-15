"""Synthetic snapshots only. All paths and policy output stay in a temporary directory."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from web_growth_guard.cli import main
from web_growth_guard.core import MAX_FILE, audit, validate_manifest
from web_growth_guard.manifest import draft_manifest

ORIGIN = "https://example.invalid"


class ManifestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.args = ["init-manifest", "--root", str(self.root), "--origin", ORIGIN]

    def page(self, name, links="", lang="vi"):
        page = self.root / name
        page.parent.mkdir(exist_ok=True, parents=True)
        page.write_text(f'<html lang="{lang}"><head>{links}</head></html>', encoding="utf-8")
        return page

    def test_cli_deterministic_draft_only(self):
        original = self.root / "manifest.json"
        original.write_text("keep")
        self.page("vi/index.html", '<link rel="canonical" href="../topic/">', "vi-VN")
        self.page("index.htm", '<link rel="canonical" href="/">', "en")
        self.page("docs/help.html", lang="")
        outputs = []
        for _ in range(2):
            with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
                self.assertEqual(main(self.args), 0)
            outputs.append(out.getvalue())
            self.assertIn("Draft", err.getvalue())
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(original.read_text(), "keep")
        draft = json.loads(outputs[0])
        self.assertEqual(draft, validate_manifest(draft))
        self.assertIsNone(draft["sitemap"])
        home, help_page, vi = draft["pages"]
        self.assertEqual(home["url"], ORIGIN + "/")
        self.assertEqual(help_page["url"], ORIGIN + "/docs/help.html")
        self.assertEqual(help_page["language"], "und")
        self.assertEqual(vi, {"file": "vi/index.html", "url": ORIGIN + "/vi/",
                              "canonical": ORIGIN + "/topic/", "language": "vi-VN",
                              "alternates": {}, "indexable": True})
        (self.root / "reviewed.json").write_text(outputs[0])
        self.assertEqual(audit(self.root, "reviewed.json")["pages_verified"], 3)

    def test_untrusted_metadata_never_controls_scope(self):
        for link in ("", '<link rel="canonical" href=" ">',
                     '<link rel="canonical" href="//other.invalid/private">',
                     '<link rel="canonical" href="/path?key=hidden">',
                     '<base href="/"><link rel="canonical" href="/wrong">',
                     '<link rel="canonical" href="/a"><link rel="canonical" href="/b">'):
            with self.subTest(link=link):
                self.page("a.html", link + '<meta name="robots" content="noindex">', "bad_lang")
                page = draft_manifest(self.root, ORIGIN)["pages"][0]
                self.assertEqual(page["url"], ORIGIN + "/a.html")
                self.assertEqual(page["canonical"], page["url"])
                self.assertTrue(page["indexable"])
                self.assertEqual(page["language"], "und")

    def test_empty_invalid_origin_and_duplicate_routes(self):
        with self.assertRaisesRegex(ValueError, "No HTML"):
            draft_manifest(self.root, ORIGIN)
        self.page("index.html")
        for bad in ("http://example.invalid", ORIGIN + "/", ORIGIN + "/path", ORIGIN + "?q=secret"):
            with self.assertRaises(ValueError):
                draft_manifest(self.root, bad)
        self.page("index.htm")
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(self.args), 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("Duplicate page URL", err.getvalue())

    def test_does_not_follow_links_or_read_special_files(self):
        page = self.page("docs/index.htm")
        for target in (page, page.parent):
            link = self.root / "link"
            link.symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symlink"):
                draft_manifest(self.root, ORIGIN)
            if target.is_dir():
                with self.assertRaisesRegex(ValueError, "Symlink"):
                    draft_manifest(link, ORIGIN)
            link.unlink()
        hard = self.root / "second.html"
        os.link(page, hard)
        with self.assertRaisesRegex(ValueError, "single-link"):
            draft_manifest(self.root, ORIGIN)
        hard.unlink()
        os.mkfifo(self.root / "pipe.html")
        with self.assertRaisesRegex(ValueError, "special"):
            draft_manifest(self.root, ORIGIN)

    def test_page_and_traversal_limits(self):
        for n in range(100):
            self.page(f"{n}.html")
        self.assertEqual(len(draft_manifest(self.root, ORIGIN)["pages"]), 100)
        with patch("web_growth_guard.manifest.MAX_ENTRIES", 50), self.assertRaisesRegex(ValueError, "entry"):
            draft_manifest(self.root, ORIGIN)
        self.page("extra.html")
        with self.assertRaisesRegex(ValueError, "100"):
            draft_manifest(self.root, ORIGIN)

    def test_byte_limits_and_unsupported_paths(self):
        page = self.page("a.html")
        page.write_bytes(b"x" * (MAX_FILE + 1))
        with self.assertRaisesRegex(ValueError, "1 MiB"):
            draft_manifest(self.root, ORIGIN)
        page.write_bytes(b"hello")
        with patch("web_growth_guard.manifest.MAX_TOTAL", 10), self.assertRaisesRegex(ValueError, "byte limit"):
            draft_manifest(self.root, ORIGIN)
        self.page("space here.html")
        with self.assertRaisesRegex(ValueError, "relative components"):
            draft_manifest(self.root, ORIGIN)
