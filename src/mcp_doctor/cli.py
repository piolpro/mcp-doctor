import argparse
import json
import sys
from .core import probe_stdio, validate_config, validate_tool_schema


def main(argv=None):
    parser = argparse.ArgumentParser(prog="mcp-doctor")
    sub = parser.add_subparsers(dest="command", required=True)
    config = sub.add_parser("check-config")
    config.add_argument("path")
    schema = sub.add_parser("check-tool")
    schema.add_argument("path")
    probe = sub.add_parser("probe")
    probe.add_argument("--command", required=True)
    probe.add_argument("--timeout", type=int, default=10)
    args = parser.parse_args(argv)
    if args.command == "check-config":
        data = json.load(open(args.path, encoding="utf-8"))
        findings = validate_config(data)
    elif args.command == "check-tool":
        findings = validate_tool_schema(json.load(open(args.path, encoding="utf-8")))
    else:
        result = probe_stdio(args.command, args.timeout)
        print(json.dumps(result, indent=2))
        return 0 if result.get("ok") else 1
    print(json.dumps(findings, indent=2))
    return 1 if any(x["severity"] == "error" for x in findings) else 0

if __name__ == "__main__":
    sys.exit(main())
