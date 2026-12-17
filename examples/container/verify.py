"""Exercise the example image as a stdio client. No host mounts or credentials."""
import json
import subprocess

frames = [
    {"id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-11-25", "capabilities": {},
        "clientInfo": {"name": "fixture-check", "version": "1"}}},
    {"method": "notifications/initialized"},
    {"id": 2, "method": "tools/list", "params": {}},
    {"id": 3, "method": "tools/call", "params": {"name": "growth_gate", "arguments": {}}},
    {"id": 4, "method": "tools/call", "params": {"name": "list_landings", "arguments": {}}},
]
payload = "".join(json.dumps({"jsonrpc": "2.0", **f}) + "\n" for f in frames)
cmd = ["docker", "run", "--rm", "-i", "--network=none", "--read-only",
       "--cap-drop=ALL", "--security-opt=no-new-privileges", "--pids-limit=16",
       "--memory=128m", "--cpus=1", "wgg-example"]
raw = subprocess.run(cmd, input=payload, text=True, stdout=subprocess.PIPE,
                     check=True, timeout=25).stdout
responses = [json.loads(line) for line in raw.splitlines()]
if [r.get("id") for r in responses] != [1, 2, 3, 4]:
    raise RuntimeError("Unexpected MCP reply sequence")
init, listing, gate, landings = [r["result"] for r in responses]
names = {t["name"] for t in listing["tools"]}
expected = {"list_landings", "growth_audit", "social_preview",
            "campaign_url", "campaign_batch", "growth_gate"}
if init["protocolVersion"] != "2025-11-25" or names != expected:
    raise RuntimeError("Unexpected protocol or tool set")
if (gate.get("isError") or landings.get("isError") or
        gate["structuredContent"]["decision"] != "CLEAR" or
        "example.invalid" not in json.dumps(landings)):
    raise RuntimeError("Unexpected example result")
print("MCP stdio 2025-11-25 | six tools | growth_gate CLEAR | synthetic landings")
