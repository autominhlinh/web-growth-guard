"""Keep the standalone replay consistent with the released package."""
import json
from pathlib import Path
import subprocess
import sys

examples = Path(__file__).resolve().parent
trial = subprocess.run(
    [sys.executable, "-I", str(examples / "recheck.py")],
    check=True, capture_output=True, text=True, timeout=20,
)
results = json.loads(trial.stdout)["cases"]
page = (examples / "repair-demo.html").read_text(encoding="utf-8")
prefix = "const cases = "
if page.count(prefix) != 1:
    raise SystemExit("Missing or ambiguous replay data")
replay, _ = json.JSONDecoder().raw_decode(page.split(prefix, 1)[1])
if replay != results or len(results) != 6:
    raise SystemExit("Replay differs from the installed package")
for item in results:
    print(item["case"], item["decision"], *item["codes"])
