# Draft a manifest and summarize a gate

Both options are available in Web Growth Guard 0.7.0. Use Linux with
Python 3.11+ in a virtual environment. Install the package with
`python -m pip install web-growth-guard==0.7.0`. Run the examples below
from the root of the [v0.7.0 source tree](https://github.com/autominhlinh/web-growth-guard/tree/v0.7.0).

## Prepare an offline draft

Use a dedicated directory containing only exports you intend to inspect. This
example uses the synthetic pages in the repository. Keep shell redirection
outside the input tree. A shell can truncate a destination before the CLI runs.

```sh
out=$(mktemp -d)
web-growth-guard init-manifest --root examples/demo/pages \
  --origin https://example.invalid > "$out/draft.json"
cat "$out/draft.json"
```

The command prints a static manifest to stdout and a review reminder to stderr.
It never writes the manifest, creates a baseline or contacts a website. On
rejection it exits 1 without printing a partial manifest.

Review every row against the routes and policies you intend to enforce.

| Field | Draft behavior |
| --- | --- |
| `file` and `url` | Paths are relative to the snapshot root. `index.html` and `index.htm` map to the containing directory with a trailing slash. Other names retain the extension. Duplicate routes are rejected. |
| `canonical` | One usable same-origin canonical is resolved relative to the inferred URL. Missing, ambiguous, external or invalid declarations and base hrefs fall back to the inferred URL. |
| `language` | The HTML language is used when it fits the manifest grammar. Review `und` for missing or invalid values. |
| `indexable` | Defaults to true even when the export contains noindex. Decide which pages belong in the index. |
| `alternates` and `sitemap` | Start empty and null respectively. Add the required alternate links and sitemap path yourself. |

For example, the demo export contains `en.html`, yet the intended public route
is `/en/`. Review the route and canonical separately. See the
[reviewed example](../examples/demo/manifest.json), whose root is one directory
higher. Save the approved policy relative to your chosen root before running
`audit`. Keep it and the baseline under maintainer control. Never regenerate
expectations from a candidate in CI.

Use an HTTPS origin with a lowercase hostname and no path or trailing slash.
The scanner accepts 1–100 lowercase `.html` or `.htm` files with ordinary
snapshot paths. Limits are 1 MiB per file, 16 MiB including the draft,
4,096 directory entries and 32 levels below the root. Symlinks, special
files and hardlinked HTML are rejected. Other regular assets are ignored.
The scanner reads language and canonical metadata from the export. Review
the resulting paths and URLs for private information before sharing them.

## Show a Markdown gate summary

This offline example reuses the demo's reviewed manifest.

```sh
out=$(mktemp -d)
web-growth-guard audit --root examples/demo > "$out/baseline.json"
web-growth-guard gate --root examples/demo --baseline "$out/baseline.json" --format markdown
```

For GitHub Actions, use a trusted baseline and an already installed CLI.
Redirect stdout directly to preserve the gate's exit status.

```yaml
- name: Check candidate HTML
  run: |
    web-growth-guard gate --root candidate --baseline reviewed.json \
      --format markdown >> "$GITHUB_STEP_SUMMARY"
```

`gate`, `growth-gate` and `live-gate` accept `--format markdown` or
`--format json` (default). The formatter uses the existing gate result.
Only `live-gate` performs the usual configured HTTPS checks. Formatting adds
no requests and never posts a comment. The summary includes declared coverage,
SHA-256 digests and the newly added or changed findings. An existing error
or incomplete evidence can still block when the first table is empty.

Each table shows up to 25 rows. Encoded cells are shortened after 320
characters. Review the full JSON output when details matter. A new live run
will collect fresh evidence with a new timestamp. Keep reports containing
private URLs out of public logs and comments.

| Exit | Meaning |
| --- | --- |
| 0 | CLEAR within the declared scope |
| 1 | Check rejected, diagnostic on stderr |
| 2 | BLOCK |
| 3 | REVIEW |

Use the JSON audit or discovery report as the baseline. A Markdown summary
is for human review only.

## Try both outcomes in GitHub Actions

The [released CLI example](../.github/workflows/gate-example.yml) installs
the 0.7.0 wheel by SHA-256 on a Linux runner. The
[example script](../examples/verify_gate.py) creates a temporary HTML page
and saves its first audit as a baseline. It checks the unchanged page, then
adds `noindex` to that same page and runs the gate again.

Run it from a checkout containing the example with the released package
installed in your virtual environment.

```sh
python -I examples/verify_gate.py
```

A successful run prints `CLEAR CLI 0` and `BLOCK CLI 2` with a `NOINDEX`
finding. The workflow succeeds only when both outcomes match. For your own
site, keep the reviewed baseline separate from candidate edits and let the
gate's exit code reach CI directly, as shown above. The example uses synthetic
HTML and needs no site credentials.
