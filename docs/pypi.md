# Web Growth Guard — Python package

A read-only SEO and landing-page regression toolkit for web developers and MCP agents. MIT; Python 3.11+; no third-party runtime dependencies. Linux/POSIX filesystem support. This is a prerelease, not a stable release.

## Install an exact version

Use a clean Linux virtual environment. For an exact version already listed on PyPI, choose that version explicitly (prereleases are not selected by ordinary pip installs by default):

```sh
python3 -m venv .venv
. .venv/bin/activate
# Only after this exact version is published on PyPI:
python -m pip install --pre 'web-growth-guard==0.6.0rc2'
web-growth-guard --version
web-growth-guard-mcp --help
```

If the version is not available on PyPI, use the existing [GitHub prerelease](https://github.com/autominhlinh/web-growth-guard/releases/tag/v0.6.0rc1) and verify its published checksum before installing the wheel. Do not install an unrelated similarly named project. A wheel install contains runtime modules and entry points, not the repository's demo files; obtain synthetic examples from the matching reviewed source checkout.

- [English quickstart](https://github.com/autominhlinh/web-growth-guard/blob/main/docs/quickstart.md)
- [Vietnamese quickstart](https://github.com/autominhlinh/web-growth-guard/blob/main/docs/quickstart-vi.md)
- [Official MCP Registry: rc1 Linux MCPB](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.autominhlinh%2Fweb-growth-guard/versions/0.6.0-rc.1)
- [Feedback and issues](https://github.com/autominhlinh/web-growth-guard/issues)

The published rc1 MCPB was exercised by manual extraction and stdio on Ubuntu 26.04 WSL2 / Python 3.14.4. It exposes six tools; the separately configured Python MCP server can expose additional tools. That evidence does not certify native Windows, macOS, graphical installation or a model-driven host. Source builds may require build dependencies. No remote MCP server, deployment, advertising access, account, API key, or telemetry is needed for offline checks.

Use only intentionally selected public HTML snapshots and operator-reviewed policy/baseline outside the snapshot root. Synthetic CLEAR/BLOCK results are not SEO rankings, traffic, security certification or deployment authorization. Never publish private reports or credentials.
