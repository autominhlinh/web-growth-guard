"""Run the released Linux CLI against a synthetic page before and after noindex."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

URL = "https://example.invalid/"
PAGE = f"""<!doctype html>
<html lang="en"><head>
<title>Demo page</title>
<meta name="description" content="An offline example">
<meta property="og:title" content="Demo">
<meta property="og:description" content="An offline example">
<meta property="og:image" content="{URL}example.png">
<link rel="canonical" href="{URL}">
</head><body>Demo</body></html>
"""
MANIFEST = {
    "origin": URL.rstrip("/"),
    "sitemap": None,
    "pages": [
        {
            "url": URL,
            "file": "index.html",
            "indexable": True,
            "language": "en",
            "canonical": URL,
            "alternates": {},
        }
    ],
}


def cli(*args):
    return subprocess.run(
        [sys.executable, "-I", "-m", "web_growth_guard", *args],
        capture_output=True, text=True, encoding="utf-8", timeout=20,
    )


def check(root, baseline, decision, code):
    result = cli("gate", "--root", str(root), "--baseline", str(baseline),
                 "--format", "markdown")
    heading = f"## Web Growth Guard - gate - {decision}"
    if result.returncode != code or heading not in result.stdout.splitlines():
        raise RuntimeError(f"Expected {decision} ({code}), got {result.returncode}\n"
                           f"{result.stderr}\n{result.stdout}")
    if decision == "BLOCK" and "NOINDEX" not in result.stdout:
        raise RuntimeError("The report did not identify the noindex regression")
    print(f"{decision} CLI {code}", flush=True)
    print(result.stdout)


def main():
    with TemporaryDirectory() as temp:
        root = Path(temp) / "candidate"
        root.mkdir()
        page = root / "index.html"
        page.write_text(PAGE, encoding="utf-8")
        (root / "manifest.json").write_text(json.dumps(MANIFEST), encoding="utf-8")

        # Freeze the known-good snapshot outside the directory being edited.
        baseline = Path(temp) / "baseline.json"
        audit = cli("audit", "--root", str(root))
        audit.check_returncode()
        baseline.write_text(audit.stdout, encoding="utf-8")
        check(root, baseline, "CLEAR", 0)

        broken = PAGE.replace("</head>", '<meta name="robots" content="noindex"></head>')
        page.write_text(broken, encoding="utf-8")
        check(root, baseline, "BLOCK", 2)


if __name__ == "__main__":
    main()
