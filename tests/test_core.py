import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mcp_doctor.core import initialize_request, validate_config, validate_tool_schema

class McpTests(unittest.TestCase):
    def test_config_requires_servers(self):
        findings = validate_config({})
        self.assertEqual(findings[0]["rule"], "MCP001")

    def test_valid_config(self):
        self.assertEqual(validate_config({"mcpServers": {"x": {"command": "python", "args": [], "env": {}}}}), [])

    def test_tool_schema(self):
        findings = validate_tool_schema({"name":"bad name", "description":"x", "inputSchema":{"type":"object","properties":{},"required":["missing"]}})
        rules = {x["rule"] for x in findings}
        self.assertIn("MCP101", rules)
        self.assertIn("MCP107", rules)
        self.assertEqual(initialize_request()["method"], "initialize")

if __name__ == "__main__":
    unittest.main()
