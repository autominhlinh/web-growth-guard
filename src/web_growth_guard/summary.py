"""Compact GitHub-flavored Markdown for already computed gate decisions."""
from urllib.parse import quote

MAX_ROWS = 25
MAX_CELL = 320


def _cell(value):
    # Keep untrusted text inside one code span, including on GitHub tables.
    text = quote(value, safe="/:._~-%")
    if len(text) > MAX_CELL:
        text = text[:MAX_CELL] + "..."
    return f"`{text or '-'}`"


def _table(title, findings):
    lines = ["", f"### {title} ({len(findings)})", ""]
    if not findings:
        return lines + ["None."]
    lines += ["| Check | URL | Severity |", "| --- | --- | --- |"]
    for item in sorted(findings, key=lambda f: (f["severity"], f["url"], f["code"]))[:MAX_ROWS]:
        cells = [_cell(item[key]) for key in ("code", "url", "severity")]
        lines.append("| " + " | ".join(cells) + " |")
    if len(findings) > MAX_ROWS:
        lines += ["", f"{len(findings) - MAX_ROWS} more. See the JSON report for all findings."]
    return lines


def render_summary(command, report, result):
    lines = [
        f"## Web Growth Guard - {command} - {result['decision']}",
        "",
        f"- **Pages verified** {report['pages_verified']}/{report['pages_expected']}",
    ]
    if command == "growth-gate":
        lines.append(f"- **Landings checked** {len(report['landings'])}/{report['landings_expected']}")
    if command == "live-gate":
        lines.append(f"- **Robots status** {_cell(report['robots']['status'])}")
    lines += [
        f"- Scope SHA-256 `{report['scope_sha256']}`",
        f"- Baseline SHA-256 `{result['baseline_digest']}`",
        f"- Current SHA-256 `{result['current_digest']}`",
    ]
    lines.extend(_table("New or changed findings", result["added"]))
    # An existing error or an incomplete collection can block with no new findings.
    added = {(f["url"], f["code"]) for f in result["added"]}
    other = [f for f in result["current_errors"] if (f["url"], f["code"]) not in added]
    if other:
        lines.extend(_table("Other current blockers", other))
    return "\n".join(lines)
