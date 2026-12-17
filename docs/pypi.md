# Web Growth Guard — Python package

Read-only SEO and landing-page regression checks for web developers and MCP agents. MIT. Linux with Python 3.11+ and no third-party runtime dependencies.

## Candidate 0.7.1rc1

This preview clarifies campaign arguments and snapshot coverage in the MCP catalog. Test the candidate wheel in a separate Linux environment. The installation and registry links below refer to the existing stable release.

## New in 0.7.0

Use `web-growth-guard init-manifest` to draft a static manifest from local HTML.
Review the suggested routes and metadata before creating a baseline.
Add `--format markdown` to `gate`, `growth-gate` or `live-gate` for a CI summary.
JSON remains the default. See [examples and limits](https://github.com/autominhlinh/web-growth-guard/blob/v0.7.0/docs/manifest-and-ci.md).

## Install the stable 0.7.0 release

Use a clean Linux virtual environment.

```sh
python3 -m venv .venv
. .venv/bin/activate
# Install the exact release
python -m pip install web-growth-guard==0.7.0
web-growth-guard --version
web-growth-guard-mcp --help
```

The [GitHub release](https://github.com/autominhlinh/web-growth-guard/releases/tag/v0.7.0) provides checksums. Obtain the matching source for synthetic demos. The wheel installs runtime modules and entry points.

- [English quickstart](https://github.com/autominhlinh/web-growth-guard/blob/v0.7.0/docs/quickstart.md)
- [Vietnamese quickstart](https://github.com/autominhlinh/web-growth-guard/blob/v0.7.0/docs/quickstart-vi.md)
- [Official MCP Registry Linux MCPB](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.autominhlinh%2Fweb-growth-guard/versions/0.7.0)
- [Feedback and issues](https://github.com/autominhlinh/web-growth-guard/issues)

The Linux MCPB exposes six offline tools. The Python package supports additional tools with explicit policies. Native Windows, macOS, graphical installation and specific model-driven clients are unverified. Offline checks require no remote MCP server, account or API key.

Use only intentionally selected public HTML snapshots and operator-reviewed policy/baseline outside the snapshot root. Synthetic CLEAR/BLOCK results are not SEO rankings, traffic, security certification or deployment authorization. Never publish private reports or credentials.
