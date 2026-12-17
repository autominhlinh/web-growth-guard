"""Build a synthetic stdio image from exactly four reviewed public fixture files."""
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

DOCKERFILE = "FROM python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3\nWORKDIR /demo\nRUN printf '%s\\n' 'web-growth-guard==0.7.0 --hash=sha256:0a5dcd5ba9dbaed71da0e15ff5e82aa0b595017095881eac148d7e9fde1ba74e' >/tmp/wheel.txt \\\n && python -I -m pip install --disable-pip-version-check --no-cache-dir --only-binary=:all: --no-deps --require-hashes -r /tmp/wheel.txt\nCOPY examples/growth/growth.json /demo/policy.json\nCOPY examples/growth/growth.json /demo/snapshot/growth.json\nCOPY examples/growth/sitemap.xml /demo/snapshot/sitemap.xml\nCOPY examples/growth/pages/en.html examples/growth/pages/vi.html /demo/snapshot/pages/\n# Synthetic example only. Never derive a real trusted baseline from a candidate.\nRUN python -I -B -m web_growth_guard growth-audit --root /demo/snapshot > /demo/baseline.json\nUSER 65532:65532\nCMD [\"python\",\"-I\",\"-B\",\"-m\",\"web_growth_guard.mcp_server\",\"--root\",\"/demo/snapshot\",\"--policy\",\"/demo/policy.json\",\"--baseline\",\"/demo/baseline.json\"]\n"

if __name__ == "__main__":
    source = Path(__file__).resolve().parents[1] / "growth"
    with TemporaryDirectory(prefix="wgg-build-") as tmp:
        context = Path(tmp)
        for name in ["growth.json", "sitemap.xml", "pages/en.html", "pages/vi.html"]:
            src = source / name
            if (source.is_symlink() or src.parent.is_symlink() or src.is_symlink()
                    or not src.is_file() or src.stat().st_size > 1048576):
                raise ValueError("Unexpected fixture")
            dest = context / "examples/growth" / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        (context / "Dockerfile").write_text(DOCKERFILE, encoding="utf-8")
        subprocess.run(["docker", "build", "-t", "wgg-example", "."],
                       cwd=context, check=True, timeout=210)
