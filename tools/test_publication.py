"""Offline release policy controls. Run from the repository root."""
import copy
import http.client
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import publication as p


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.lock = {"tag": "v1.2.3", "sha256": {f: "a" * 64 for f in p.names("1.2.3")}}
        self.tag = self.lock["tag"]
        self.version = p.stable(self.tag)
        self.sha = "a" * 40
        self.env = dict(GITHUB_ACTOR=p.OWNER, GITHUB_TRIGGERING_ACTOR=p.OWNER,
                        GITHUB_EVENT_NAME="release", GITHUB_SHA=self.sha, GITHUB_REPOSITORY=p.REPO,
                        GITHUB_REF="refs/tags/" + self.tag)
        self.release = dict(author={"login": p.OWNER}, tag_name=self.tag, draft=False, prerelease=False)
        self.event = dict(action="published", release=self.release, repository=dict(id=p.REPO_ID, fork=False))
        self.ci = [dict(head_sha=self.sha, event="push", head_branch="main", status="completed", conclusion="success")]

    def test_context(self):
        p.context(self.env, self.event, self.tag, self.sha, self.ci)
        for obj, field, bad in [
            (self.env, "GITHUB_ACTOR", "someone"), (self.env, "GITHUB_TRIGGERING_ACTOR", "other"),
            (self.env, "GITHUB_EVENT_NAME", "workflow_dispatch"), (self.env, "GITHUB_REF", "refs/heads/main"),
            (self.env, "GITHUB_SHA", "b" * 40), (self.env, "GITHUB_REPOSITORY", "other/repository"),
            (self.event["repository"], "fork", True), (self.event["repository"], "id", 0),
            (self.release["author"], "login", "other"), (self.release, "draft", True),
            (self.release, "prerelease", True), (self.release, "tag_name", "v9.9.9"),
            (self.ci[0], "conclusion", "failure"), (self.ci[0], "event", "pull_request"),
            (self.ci[0], "head_sha", "c" * 40), (self.ci[0], "head_branch", "other"),
        ]:
            with self.subTest(field=field), patch.dict(obj, {field: bad}), self.assertRaises(ValueError):
                p.context(self.env, self.event, self.tag, self.sha, self.ci)

    def test_lock(self):
        p.validate_lock(self.lock, self.tag)
        for tag in ["v1.2.3-beta.1", "v1.02.3", "v1.2.3\n", "desktop-v1.2.3", "main", "v1.2.3/other"]:
            with self.assertRaises(ValueError):
                p.stable(tag)
        for value in ["", "0" * 63, "X" * 64]:
            with patch.dict(self.lock["sha256"], {p.SUMS: value}), self.assertRaises(ValueError):
                p.validate_lock(self.lock, self.tag)
        with patch.dict(self.lock["sha256"], {"extra": "0"*64}), self.assertRaises(ValueError):
            p.validate_lock(self.lock, self.tag)

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            files = sorted(p.names(self.version) - {p.SUMS})
            for f in files:
                (path / f).write_bytes(b"sample")
            sums = "".join(p.digest(b"sample") + "  " + f + "\n" for f in files)
            (path / p.SUMS).write_text(sums)
            p.lock_for(path, self.tag)
            (path / files[0]).write_bytes(b"changed")
            with self.assertRaises(ValueError):
                p.lock_for(path, self.tag)
            (path / "extra").write_bytes(b"sample")
            with self.assertRaises(ValueError):
                p.lock_for(path, self.tag)

    def test_registry(self):
        server = p.metadata(self.tag, self.lock["sha256"])
        self.assertEqual(server["name"], p.NAME)
        self.assertTrue(server["packages"][0]["identifier"].startswith(p.HOME + "/releases/download/" + self.tag + "/"))
        state = dict(status="active", isLatest=True)
        obj = {"server": copy.deepcopy(server), "_meta": {"io.modelcontextprotocol.registry/official": state}}
        with patch.object(p, "get", return_value=json.dumps(obj).encode()):
            self.assertTrue(p.mcp_status(server, self.version))
        for target, key, value in [(state, "status", "deleted"), (state, "isLatest", False),
                                   (obj["server"], "name", "other"),
                                   (obj["server"]["packages"][0], "fileSha256", "0"*64)]:
            with patch.dict(target, {key: value}), patch.object(p, "get", return_value=json.dumps(obj).encode()):
                with self.assertRaises(ValueError):
                    p.mcp_status(server, self.version)

    def test_readback_after_disconnect(self):
        for error in (ConnectionResetError(), http.client.IncompleteRead(b"partial")):
            with tempfile.TemporaryDirectory() as temp:
                lock = Path(temp) / "sample.json"
                lock.write_text(json.dumps(self.lock))
                with patch.object(p, "LOCK", lock), patch.object(p.time, "sleep"), patch.object(
                        p, "check_registry", side_effect=[error, {"mcp": True, "pypi": True}]) as readback:
                    p.main("readback")
                    self.assertEqual(readback.call_count, 2)

    def test_retry(self):
        self.assertTrue(p.newer("0.10.0", "0.9.0"))
        self.assertFalse(p.newer("0.9.0", "0.10.0"))
        self.assertFalse(p.newer("0.9.0", "0.9.0"))
        with patch.object(p, "mcp_status", return_value=True), patch.object(p, "pypi_status", return_value=False):
            states = p.check_registry(self.tag, self.lock["sha256"])
            self.assertTrue(states["mcp"])
            self.assertFalse(states["pypi"])
        with patch.object(p, "mcp_status", return_value=False), patch.object(p, "get", return_value=json.dumps(
                {"server": {"name": p.NAME, "version": "0.0.0"}}).encode()), patch.object(p, "pypi_status", return_value=True):
            self.assertFalse(p.check_registry(self.tag, self.lock["sha256"])["mcp"])
            with self.assertRaises(ValueError):
                p.check_registry(self.tag, self.lock["sha256"], final=True)


if __name__ == "__main__":
    unittest.main()
