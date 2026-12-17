"""Check a missing hreflang return link via local MCP stdio on Linux."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

PROTOCOL = "2025-11-25"
RETURN_LINK = '<link rel="alternate" hreflang="en" href="https://example.invalid/en/">'


def invoke(module, args, payload=b""):
    return subprocess.run(
        [sys.executable, "-I", "-m", module, *args], input=payload,
        capture_output=True, timeout=15, check=True,
    ).stdout


def gate(root, policy, baseline):
    """One new stdio process per case. Only the test client changes the fixture."""
    frames = [
        {"id": 1, "method": "initialize", "params": {
            "protocolVersion": PROTOCOL, "capabilities": {},
            "clientInfo": {"name": "return-link-example", "version": "1"},
        }},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/list", "params": {}},
        {"id": 3, "method": "tools/call", "params": {"name": "growth_gate", "arguments": {}}},
    ]
    payload = b"".join((json.dumps({"jsonrpc": "2.0", **f}) + "\n").encode() for f in frames)
    raw = invoke("web_growth_guard.mcp_server", [
        "--root", root, "--policy", policy, "--baseline", baseline,
    ], payload)
    replies = [json.loads(line) for line in raw.splitlines()]
    if [r.get("id") for r in replies] != [1, 2, 3]:
        raise RuntimeError("Unexpected response sequence")
    init, listing, call = (r["result"] for r in replies)
    names = {tool["name"] for tool in listing["tools"]}
    if init["protocolVersion"] != PROTOCOL or "growth_gate" not in names or call["isError"]:
        raise RuntimeError("Expected a working gate with the reviewed baseline")
    return call["structuredContent"]


def main():
    with TemporaryDirectory(prefix="wgg-return-link-") as work:
        directory = Path(work)
        root = directory / "snapshot"
        shutil.copytree(Path(__file__).resolve().parent / "growth", root)
        policy = directory / "policy.json"
        shutil.copyfile(root / "growth.json", policy)
        baseline = directory / "baseline.json"
        baseline.write_bytes(invoke("web_growth_guard", ["growth-audit", "--root", root]))
        page = root / "pages" / "vi.html"
        original = page.read_text(encoding="utf-8")
        if original.count(RETURN_LINK) != 1:
            raise RuntimeError("Expected one English alternate in the Vietnamese fixture")
        broken = original.replace(RETURN_LINK, "")
        digest = None
        for name, html, expected in [
            ("original", original, "CLEAR"),
            ("missing return", broken, "BLOCK"),
            ("restored", original, "CLEAR"),
        ]:
            page.write_text(html, encoding="utf-8")
            result = gate(root, policy, baseline)
            codes = sorted({item["code"] for item in result["current_errors"]})
            if result["decision"] != expected or (expected == "BLOCK" and "HREFLANG_RECIPROCITY" not in codes):
                raise RuntimeError((name, result["decision"], codes))
            digest = digest or result["baseline_digest"]
            if not digest or result["baseline_digest"] != digest:
                raise RuntimeError("Baseline changed between cases")
            print(name, expected, *codes)


if __name__ == "__main__":
    main()
