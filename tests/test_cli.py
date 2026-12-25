import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.skill = Path(__file__).resolve().parents[1]
        self.plan = json.loads((self.skill / "assets/example.json").read_text())

    def put(self, name, text):
        (self.root / name).write_bytes(text.encode())

    def check(self, *args, code=0):
        self.put("plan.json", json.dumps(self.plan))
        result = subprocess.run(
            [sys.executable, "-B", str(self.skill / "scripts/check.py"), *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        if code == 2:
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(result.stdout)
            return
        return json.loads(result.stdout)


class Reconciliation(Case):
    def test_literal_rows(self):
        self.plan = {"before": "a", "after": "b"}
        self.put("a", "id,x\n001,0\n001,0\n1,\n")
        self.put("b", "id,x\n1,\n001,0\n001,0\n")
        self.check("plan.json")
        self.put("b", "id,x\n1,0\n001,\n1,\n")
        result = self.check("plan.json", "--out", "new.json", code=1)
        self.assertEqual(result["missing"], [{"row": ["001", "0"], "count": 2}])
        self.assertEqual(json.loads((self.root / "new.json").read_text()), result)
        self.check("plan.json", "--out", "new.json", code=2)

    def test_left_join(self):
        self.put("before.csv", "id\n01\n01\n")
        self.put("lookup.csv", "id,x\n01,=1\n")
        self.put("after.csv", "id,x\n01,=1\n01,=1\n")
        self.check("plan.json")
        self.put("lookup.csv", "id,x\n1,a\n")
        self.put("after.csv", "id,x\n01,\n01,\n")
        self.assertEqual(self.check("plan.json", code=1)["unmatched_keys"], {"01": 2})
        self.put("lookup.csv", "id,x\n1,a\n1,b\n")
        self.check("plan.json", code=2)

    def test_malformed_and_schema(self):
        self.plan = {"before": "a", "after": "b"}
        self.put("a", "id,x\n1,y\n")
        for bad in ["id,x\n1\n", "id,id\na,b\n", 'id,x\n1,"a\n', "id,x\n", ""]:
            self.put("b", bad)
            self.check("plan.json", code=2)
        self.put("b", "x,id\n1,y\n")
        self.assertFalse(self.check("plan.json", code=1)["rows_compared"])

    def test_invalid_manifest(self):
        self.plan = []
        self.check("plan.json", code=2)

    def test_same_input_and_quoting(self):
        self.plan = {"before": "a", "after": "a"}
        self.put("a", 'id,x\n01,"a""b\nc"\n')
        self.check("plan.json", code=2)
        self.plan["after"] = "b"
        self.put("b", 'id,x\n01,"a""b\nc"\n')
        self.check("plan.json")
        self.put("b", 'id,x\n01,a"b\n')
        self.check("plan.json", code=2)
