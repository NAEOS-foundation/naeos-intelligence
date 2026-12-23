#!/usr/bin/env python3
"""Regression test: structural NEVD invariant failures must fail the CLI."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class AuditInventoryExitCodeTests(unittest.TestCase):
    def test_structural_invariant_failure_returns_nonzero(self) -> None:
        script = Path(__file__).with_name("nevd_audit_inventory.py").resolve()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "records.jsonl").write_text(
                json.dumps({
                    "label": {"validity": "VALID"},
                    "scenario": {"split": "train", "scenario_id": "synthetic-case"},
                }) + "\n",
                encoding="utf-8",
            )
            output = root / "audit.json"
            result = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--root",
                    str(root),
                    "--output",
                    str(output),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(
                result.returncode,
                0,
                "structural invariant violations must produce a non-zero exit",
            )
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertFalse(report["structural_checks_pass"])
            self.assertFalse(report["structural_checks"]["expected_label_balance"])
            self.assertFalse(report["structural_checks"]["expected_split_sizes"])


if __name__ == "__main__":
    unittest.main()
