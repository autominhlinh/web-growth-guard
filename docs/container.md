# Try MCP stdio with a disposable bilingual example

The image contains two fictional pages and a baseline generated from those fixed pages. It cannot assess your website. The demo builds from the repository root with a temporary build context containing only a generated Dockerfile and four allowlisted fixture files. Use a clean checkout and a current Docker engine on Linux. Building needs access to Docker Hub and PyPI.

```sh
python3 -I examples/container/build.py
python3 -I examples/container/verify.py
```

The client starts one disposable non-root container without network access, host mounts or a writable root filesystem. It initializes MCP, checks the six advertised tools, calls `growth_gate` and lists the example landings. Expect `CLEAR` for the synthetic baseline. There is no live discovery or deployment.

To use another stdio client, point its command at the following invocation in an isolated profile.

```sh
docker run --rm -i --network=none --read-only --cap-drop=ALL --security-opt=no-new-privileges --memory=128m --pids-limit=16 --cpus=1 wgg-example
```

For a deliberate regression and a repair, follow the [return-link experiment](mcp-return-link.md). Real checks require separate operator-approved inputs. Never generate a trusted baseline from the edit you are trying to review. See [the public Glama entry](https://glama.ai/mcp/servers/autominhlinh/web-growth-guard) for catalog status. This image is an example and is not published by the workflow.
