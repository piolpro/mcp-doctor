# mcp-doctor

Validate MCP server configuration, JSON-RPC initialization and tool schemas for local AI agents.

![CI](https://github.com/piolpro/mcp-doctor/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`mcp-doctor` catches common Model Context Protocol integration failures before an agent starts: malformed server entries, missing commands, invalid tool schemas and basic stdio handshake problems.

## Features

- Validates `mcpServers` configuration files
- Checks tool names, descriptions and JSON Schema structure
- Can probe stdio MCP servers with an initialize request
- Explains findings with stable rule IDs
- CI-friendly exit codes

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
mcp-doctor check-config ~/.config/mcp.json
mcp-doctor probe --command "python server.py" --timeout 10
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
