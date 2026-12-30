# Web Growth Guard

A template update left the Vietnamese page looking fine. Its canonical link now points to the English page, and a robots tag says `noindex`.

**[Find both changes in the browser](https://autominhlinh.github.io/web-growth-guard/check/)** using sample HTML. Then correct the tags and check again.

[Try the multilingual lab](https://autominhlinh.github.io/web-growth-guard-examples/multilingual/) to spot a broken link between translations and decide which pages belong in the sitemap.

## Run the same regression locally

From a source checkout on Linux with Python 3.11 or newer, run this offline example.

```sh
PYTHONPATH=src python examples/demo_regression.py
```

Expect `BLOCK` with `CANONICAL_MISMATCH` and `NOINDEX` on `/vi/`. The script exits successfully because it caught both mistakes in a temporary copy. It leaves the example pages intact.

## When a small check is enough

If your template test already asserts the expected canonical and robots tag on one page, keep it. Use a reviewed snapshot when a change also has to preserve return links between translations or sitemap membership. [See which checks made a difference](docs/quickstart.md#ten-checks-on-two-pages).

For your own pages, review the [manifest](examples/demo/manifest.json), create a baseline from a known good export and check the candidate against it. A missing page blocks the check. A new warning calls for review. `CLEAR` describes the declared checks only. It cannot predict search rankings or grant permission to deploy.

- [Linux setup and reference](docs/quickstart.md) · [Hướng dẫn tiếng Việt](docs/quickstart-vi.md)
- [Run a check on a pull request](https://github.com/autominhlinh/web-growth-guard-action) · [Try a sample site](https://github.com/autominhlinh/web-growth-guard-examples) · [VS Code](https://github.com/autominhlinh/web-growth-guard-vscode)

## Local MCP stdio (limited compatibility preview)

Use a dedicated, shareable snapshot and keep the approved policy and baseline outside it. Review what your host can access before connecting. [Read the setup and limits](docs/quickstart.md#local-mcp-stdio-limited-compatibility-preview).

[Release 0.7.1](https://github.com/autominhlinh/web-growth-guard/releases/tag/v0.7.1) · [Contribute a synthetic example](CONTRIBUTING.md) · [Report a security issue privately](SECURITY.md) · [MIT](LICENSE)
