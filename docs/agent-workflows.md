# Check an AI-assisted template edit before merging

A template edit removes the return link from Vietnamese to English. Both pages still render. A check against the reviewed language map catches the missing link.

[Open the interactive replay](https://autominhlinh.github.io/web-growth-guard/) or open [repair-demo.html](../examples/repair-demo.html) locally in a browser. The page replays six synthetic results. The Python example runs the checks.

## Run the six cases

Use a fresh Linux directory with Git and Python 3.11 or later. The example lives on the main branch and uses the published 0.7.0 wheel. Inspect [the script](../examples/recheck.py) before running it.

```sh
git clone --depth 1 https://github.com/autominhlinh/web-growth-guard.git
cd web-growth-guard
python3 -m venv .venv
. .venv/bin/activate
printf '%s\n' 'web-growth-guard==0.7.0 --hash=sha256:0a5dcd5ba9dbaed71da0e15ff5e82aa0b595017095881eac148d7e9fde1ba74e' > .venv/wgg.txt
python -m pip install --only-binary=:all: --no-deps --require-hashes -r .venv/wgg.txt
python -I examples/recheck.py
```

Cloning and installing need network access. The trial runs in memory with two synthetic pages, a sitemap and one fixed policy.

| Case | Expected | What to do |
| --- | --- | --- |
| clean | CLEAR | Keep the reviewed baseline |
| duplicate | BLOCK · CANONICAL_MISMATCH | Remove the redundant tag |
| conflict | BLOCK · CANONICAL_MISMATCH | Verify the intended URL and keep one tag |
| missing-return | BLOCK · HREFLANG_RECIPROCITY and HREFLANG_EXPECTED_MISMATCH | Restore the English alternate on the Vietnamese page |
| noindex | BLOCK · NOINDEX | Check indexing intent before removing the directive |
| repaired | CLEAR | Keep the title edit and restore the required tags |

A successful trial exits 0 because all six expected decisions matched. Each case is generated independently. The demo never edits your website.

## GitHub Actions

The [read-only example workflow](../.github/workflows/gate-example.yml) verifies the released package, runs the CLI example and checks the six cases against the replay. See [runs](https://github.com/autominhlinh/web-growth-guard/actions/workflows/gate-example.yml).

For your own site, use the [gate step](manifest-and-ci.md) with the reviewed baseline kept outside the candidate checkout. Let the real gate exit code reach CI. Keep private reports out of public logs. Never regenerate the trusted baseline from the proposed change just to clear the check.

## Codex and Claude Code

The simplest workflow needs only the installed CLI. In a trusted Linux checkout with the virtual environment above, give your coding assistant this task.

> Run the synthetic example with `.venv/bin/python -I examples/recheck.py`. Explain the difference between duplicate and conflicting canonicals. Identify the missing return link and propose a minimal template edit. Leave the files, baseline and deployment untouched.

### Optional local MCP preview

The stdio server implements a limited tool subset. The commands below are configuration examples based on the [Codex CLI](https://developers.openai.com/codex/mcp/) and [Claude Code](https://code.claude.com/docs/en/mcp) guides. End-to-end compatibility with either host is unverified. Use a disposable host profile in a trusted project. The registration commands persist settings, so choose one host and check its current help and scope first.

From the same checkout with the environment active, prepare a fresh directory outside the snapshot. Inspect [the synthetic policy](../examples/growth/growth.json) first.

```sh
review="$(mktemp -d)" &&
cp examples/growth/growth.json "$review/policy.json" &&
web-growth-guard growth-audit --root examples/growth > "$review/baseline.json"
```

Check that the audit succeeded and review the JSON before continuing. Keep the directory and checkout available while the host uses them. For Codex CLI, in an isolated profile, run

```sh
codex mcp add wgg-demo -- "$PWD/.venv/bin/web-growth-guard-mcp" \
  --root "$PWD/examples/growth" --policy "$review/policy.json" --baseline "$review/baseline.json"
```

For Claude Code, use local scope in the same shell instead

```sh
claude mcp add --transport stdio --scope local wgg-demo -- "$PWD/.venv/bin/web-growth-guard-mcp" \
  --root "$PWD/examples/growth" --policy "$review/policy.json" --baseline "$review/baseline.json"
```

Restart the host if needed. Check for `list_landings` and `growth_gate`. Ask it to list the synthetic landings and report the gate decision without editing anything. The MCP fixture uses the separate growth policy. It does not run the six-case trial. If startup fails, check absolute paths, file permissions and protocol compatibility. Remove the demo registration using the host's MCP settings before deleting the temporary files.

Use only data you can share with the host. The adapter is read-only, but the host may have other tools or send content to a model provider. See [the compatibility scope](../README.md#local-mcp-stdio-limited-compatibility-preview).

## Share a result

In [issue #1](https://github.com/autominhlinh/web-growth-guard/issues/1), include your OS family, Python and package versions, install method, case name, expected and actual finding, and what you did next. Distinguish the demo from your own CI. Only link a public run if you have permission. Omit private URLs, account details, HTML, secrets and raw logs.
