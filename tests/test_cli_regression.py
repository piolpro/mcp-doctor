from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mcp_doctor.cli import main

class ShapeTests(unittest.TestCase):
    def test_non_object_documents_return_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "input.json")
            for command, rule in [("check-config", "MCP001"), ("check-tool", "MCP100")]:
                for value in [None, [], False, "text", 7]:
                    with self.subTest(command=command, value=value):
                        p.write_text(json.dumps(value), encoding="utf-8")
                        with redirect_stdout(io.StringIO()) as out:
                            self.assertEqual(main([command, str(p)]), 1)
                        self.assertEqual(json.loads(out.getvalue())[0]["rule"], rule)
