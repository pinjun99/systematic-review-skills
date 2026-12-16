# Copyright 2026 Ooi Pin Jun
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Tests for review_support.py classification, artifact integrity, and Phase 6 gate."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SHARED_DIR = Path(__file__).resolve().parents[1]
if str(SHARED_DIR) not in sys.path:
    sys.path.insert(0, str(SHARED_DIR))

import review_support as rs


class ReviewSupportClassificationTests(unittest.TestCase):
    def test_mapping_branches(self):
        cases = [
            ("intervention", "PICOST", "END_TO_END_SUPPORTED", "PHASE_18"),
            ("exposure", "PECO", "PARTIAL_PIPELINE_ONLY", "PHASE_13_PLANNING"),
            ("condition", "CoCoPop", "PARTIAL_PIPELINE_ONLY", "PHASE_11"),
            ("prevalence", "Custom", "PARTIAL_PIPELINE_ONLY", "PHASE_11"),
            ("qualitative", "SPIDER", "PARTIAL_PIPELINE_ONLY", "PHASE_10"),
            ("qualitative", "PICo", "PARTIAL_PIPELINE_ONLY", "PHASE_10"),
            ("diagnostic", "UNKNOWN_FRAMEWORK", "UNSUPPORTED_DOWNSTREAM_BRANCH", "PHASE_5"),
        ]
        for question_type, framework, expected_status, expected_phase in cases:
            with self.subTest(question_type=question_type, framework=framework):
                artifact = rs.classify_support(question_type, framework)
                self.assertEqual(expected_status, artifact["support_status"])
                self.assertEqual(
                    expected_phase, artifact["last_guaranteed_supported_phase"]
                )

    def test_classify_is_deterministic_with_identical_hash(self):
        first = rs.classify_support("intervention", "PICOST")
        second = rs.classify_support("intervention", "PICOST")
        self.assertEqual(first["support_artifact_hash"], second["support_artifact_hash"])
        self.assertEqual(first, second)

    def test_tampered_artifact_fails_validation(self):
        artifact = copy.deepcopy(rs.classify_support("exposure", "PECO"))
        artifact["support_status"] = rs.END_TO_END
        with self.assertRaises(rs.SupportGateError):
            rs.validate_support_artifact(artifact)

    def test_enforce_phase6_gate_allows_end_to_end_and_blocks_partial_or_unsupported(self):
        supported = rs.classify_support("intervention", "PICOST")
        gate_result = rs.enforce_phase6_gate(supported)
        self.assertTrue(gate_result["allowed"])
        self.assertEqual("NORMAL_CONTINUATION", gate_result["mode"])

        for question_type, framework in [
            ("exposure", "PECO"),
            ("diagnostic", "UNKNOWN_FRAMEWORK"),
        ]:
            with self.subTest(framework=framework):
                blocked = rs.classify_support(question_type, framework)
                with self.assertRaises(rs.SupportGateError):
                    rs.enforce_phase6_gate(blocked)


class ReviewSupportCliTests(unittest.TestCase):
    SCRIPT = str(SHARED_DIR / "review_support.py")

    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, self.SCRIPT, *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cli_classify_writes_json_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "support.json"
            proc = self._run_cli(
                "classify",
                "--question-type",
                "intervention",
                "--framework",
                "PICOST",
                "--output",
                str(out_path),
            )
            self.assertEqual(0, proc.returncode, proc.stderr)
            written = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual("END_TO_END_SUPPORTED", written["support_status"])
            original_bytes = out_path.read_bytes()

            overwrite = self._run_cli(
                "classify",
                "--question-type",
                "exposure",
                "--framework",
                "PECO",
                "--output",
                str(out_path),
            )
            self.assertEqual(2, overwrite.returncode)
            self.assertIn("review-support error:", overwrite.stderr)
            self.assertEqual(original_bytes, out_path.read_bytes())

    def test_cli_enforce_phase6_exits_2_on_unsupported_artifact(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            support_path = Path(tmpdir) / "unsupported.json"
            gate_path = Path(tmpdir) / "gate.json"
            classify = self._run_cli(
                "classify",
                "--question-type",
                "diagnostic",
                "--framework",
                "UNKNOWN_FRAMEWORK",
                "--output",
                str(support_path),
            )
            self.assertEqual(0, classify.returncode, classify.stderr)

            enforce = self._run_cli(
                "enforce-phase6",
                "--support",
                str(support_path),
                "--output",
                str(gate_path),
            )
            self.assertEqual(2, enforce.returncode)
            self.assertIn("review-support error:", enforce.stderr)
            self.assertFalse(gate_path.exists())


if __name__ == "__main__":
    unittest.main()
