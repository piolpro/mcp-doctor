import json
import os
import re
import shlex
import subprocess
import time

NAME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9_-]{0,63}$")


def finding(rule, severity, message, path=None):
    return {"rule": rule, "severity": severity, "message": message, "path": path}


def validate_config(config):
    findings = []
    servers = config.get("mcpServers") if isinstance(config, dict) else None
    if not isinstance(servers, dict) or not servers:
        return [finding("MCP001", "error", "configuration must contain a non-empty mcpServers object", "mcpServers")]
    for name, server in servers.items():
        path = "mcpServers." + name
        if not isinstance(server, dict):
            findings.append(finding("MCP002", "error", "server entry must be an object", path))
            continue
        command = server.get("command")
        if not isinstance(command, str) or not command.strip():
            findings.append(finding("MCP003", "error", "server command is missing or empty", path + ".command"))
        args = server.get("args", [])
        if not isinstance(args, list) or not all(isinstance(x, str) for x in args):
            findings.append(finding("MCP004", "error", "args must be a list of strings", path + ".args"))
        env = server.get("env", {})
        if not isinstance(env, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in env.items()):
            findings.append(finding("MCP005", "error", "env must be an object of string values", path + ".env"))
    return findings


def validate_tool_schema(tool):
    findings = []
    if not isinstance(tool, dict):
        return [finding("MCP100", "error", "tool must be an object")]
    name = tool.get("name")
    if not isinstance(name, str) or not NAME_RE.match(name):
        findings.append(finding("MCP101", "error", "tool name must start with a letter and use only letters, digits, hyphen or underscore", "name"))
    if not isinstance(tool.get("description"), str) or len(tool.get("description", "").strip()) < 10:
        findings.append(finding("MCP102", "warning", "tool should have a useful description of at least 10 characters", "description"))
    schema = tool.get("inputSchema")
    if not isinstance(schema, dict):
        findings.append(finding("MCP103", "error", "inputSchema must be an object", "inputSchema"))
        return findings
    if schema.get("type") != "object":
        findings.append(finding("MCP104", "warning", "inputSchema type should normally be object", "inputSchema.type"))
    properties = schema.get("properties", {})
    if not isinstance(properties, dict):
        findings.append(finding("MCP105", "error", "inputSchema.properties must be an object", "inputSchema.properties"))
    required = schema.get("required", [])
    if not isinstance(required, list) or not all(isinstance(x, str) for x in required):
        findings.append(finding("MCP106", "error", "inputSchema.required must be a list of strings", "inputSchema.required"))
    elif isinstance(properties, dict):
        for item in required:
            if item not in properties:
                findings.append(finding("MCP107", "error", "required property '{}' is not declared".format(item), "inputSchema.required"))
    return findings


def initialize_request(protocol_version="2024-11-05"):
    return {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": protocol_version,
            "capabilities": {},
            "clientInfo": {"name": "mcp-doctor", "version": "0.1.0"},
        },
    }


def probe_stdio(command, timeout=10):
    argv = shlex.split(command)
    started = time.time()
    try:
        proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except OSError as exc:
        return {"ok": False, "error": str(exc)}
    try:
        request = json.dumps(initialize_request()) + "\n"
        stdout, stderr = proc.communicate(request, timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        return {"ok": False, "error": "server did not answer initialize within {} seconds".format(timeout)}
    line = next((x for x in stdout.splitlines() if x.strip().startswith("{")), "")
    try:
        response = json.loads(line) if line else {}
    except json.JSONDecodeError:
        response = {}
    return {"ok": bool(response.get("result")), "response": response, "stderr": stderr[-1000:], "elapsed_seconds": time.time() - started}
