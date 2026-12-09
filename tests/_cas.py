"""Shared helpers: a temp CAS_ROOT and a CLI runner for the tools."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOOLS = REPO / "tools"
sys.path.insert(0, str(TOOLS))

HEADER = "date,company,key,website,contact_name,contact_role,channel,status,fit,score,deal_value,next_step,next_date,notes,outreach_dir,source"


class CasCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()

    def run_tool(self, tool, *args, stdin=None):
        env = dict(os.environ, CAS_ROOT=str(self.root), PYTHONIOENCODING="utf-8")
        return subprocess.run(
            [sys.executable, str(TOOLS / tool), *args], input=stdin, capture_output=True,
            text=True, encoding="utf-8", env=env,
        )

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_json(self, rel, data):
        return self.write(rel, json.dumps(data))

    def write_pipeline(self, *rows):
        """rows: dicts with any pipeline columns."""
        cols = HEADER.split(",")
        lines = [HEADER] + [",".join(r.get(c, "") for c in cols) for r in rows]
        return self.write("pipeline.csv", "\n".join(lines) + "\n")

    def seen(self):
        return json.loads((self.root / "prospects" / "seen_leads.json").read_text(encoding="utf-8"))

    def write_seen(self, leads):
        return self.write_json("prospects/seen_leads.json", {"version": 1, "leads": leads})
