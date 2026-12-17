# Catch a missing hreflang return link over MCP stdio

The English page still points at the Vietnamese translation. The Vietnamese page renders normally, but its template has lost one line in the head.

```html
<link rel="alternate" hreflang="en" href="https://example.invalid/en/">
```

This experiment isolates the effect of that edit on a two-page export. It uses a local test client, the 0.7.0 Python package and a single trusted baseline. It needs no API key, model, real website or changes to your MCP settings.

## Reproduce on Linux

Use Python 3.11+ and a new directory. Review [the client](../examples/mcp_return_link.py) and [the synthetic policy](../examples/growth/growth.json) first. The client is on the main branch and runs against the published wheel. Git and pip need a network connection for setup.

```sh
git clone --depth 1 https://github.com/autominhlinh/web-growth-guard.git
cd web-growth-guard
python3 -m venv .venv
printf '%s\n' 'web-growth-guard==0.7.0 --hash=sha256:0a5dcd5ba9dbaed71da0e15ff5e82aa0b595017095881eac148d7e9fde1ba74e' > .venv/wgg.txt
.venv/bin/python -m pip install --only-binary=:all: --no-deps --require-hashes -r .venv/wgg.txt
.venv/bin/python -I examples/mcp_return_link.py
```

The last command runs offline. The client copies the synthetic export to a temporary directory and saves the policy and baseline outside that copy. Only the test client edits the copy. For each case it starts a fresh read-only stdio server, initializes protocol 2025-11-25, lists the tools and calls `growth_gate` with empty arguments. It checks the baseline digest across the three runs.

```text
original CLEAR
missing return BLOCK CLUSTER_MEMBERSHIP_DRIFT HREFLANG_EXPECTED_MISMATCH HREFLANG_RECIPROCITY
restored CLEAR
```

Exit 0 means the test saw all three expected decisions, including the deliberate failure. A real deployment must use the actual [gate exit status](manifest-and-ci.md), independently reviewed policy and a trusted baseline outside the candidate checkout.

## Why one edit produces three findings

| Finding | Evidence in this fixture |
| --- | --- |
| HREFLANG_RECIPROCITY | The English page names a translation that no longer links back. |
| HREFLANG_EXPECTED_MISMATCH | The Vietnamese page is missing a target explicitly required by its page policy. |
| CLUSTER_MEMBERSHIP_DRIFT | The growth policy also requires every member of the pair to publish the complete language map. |

The [browser replay](https://autominhlinh.github.io/web-growth-guard/) uses the simpler page checks. The cluster check comes from the additional growth policy in this experiment. Fix the missing tag once and rerun before treating the findings as three separate tasks. CLEAR only covers the declared static checks.

## Compare results

A useful [field report](https://github.com/autominhlinh/web-growth-guard/issues/1) includes your OS family, Python and package versions, what you ran, the observed decision sequence and which finding helped you locate the change. Say whether you tried the fixture or your own CI. For a host-specific problem use the [compatibility form](https://github.com/autominhlinh/web-growth-guard/issues/new?template=compatibility.yml). Leave out private URLs, HTML, credentials and raw logs.

This test exercises the Python stdio adapter. Graphical MCPB installation, a model-driven session and support for newer protocols are separate questions. See the [host guide](agent-workflows.md) for setup examples.
