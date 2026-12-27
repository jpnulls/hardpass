#!/usr/bin/env python3
# Copyright (c) 2026 Jeferson Propheta. SPDX-License-Identifier: MIT
"""A check that never failed proves little: require a captured known-bad attempt."""
import copy
import json
import sys
import unittest

import gate
import test_command_gate as commands

GOOD = "A useful, complete deliverable.\n"


class SensitivityTests(commands.CommandGateTests):
    """Reruns the command-gate suite with the opt-in field present but empty."""

    def setUp(self):
        super().setUp()
        self.contract["sensitivity_checks"] = {}
        self.rehash_contract()


class KnownBadReceiptTests(unittest.TestCase):
    run_cli = commands.CommandGateTests.run_cli
    assert_decision = commands.CommandGateTests.assert_decision
    rehash_contract = commands.CommandGateTests.rehash_contract
    capture = commands.CommandGateTests.capture

    def setUp(self):
        commands.CommandGateTests.setUp(self)
        self.contract["sensitivity_checks"] = {"main-action": ["artifact.txt"]}
        self.rehash_contract()

    def refresh(self):
        names = ["artifact.txt", "test.log", "view.png", "verify_artifact.py"]
        for key in ("capture", "red"):
            if key in self.report["evidence"]:
                name = self.report["evidence"][key]["path"]
                names.extend([name, name + ".stdout", name + ".stderr"])
        self.report["snapshot"] = gate.snapshot(self.root, names)
        for critic in self.report["critics"]:
            critic["snapshot_id"] = self.report["snapshot"]["id"]
        self.rehash_contract()

    def capture_red(self, artifact="Broken\n", name="red-1.json"):
        (self.root / "artifact.txt").write_text(artifact)
        code, receipt = self.run_cli([
            "run-check", "--root", str(self.root), "--contract", str(self.root / "contract.json"),
            "--check", "main-action", "--out", name])
        self.report["evidence"]["red"] = {"path": name, "kind": "test"}
        self.report["checks"][0]["red_receipt"] = "red"
        (self.root / "artifact.txt").write_text(GOOD)
        return code, receipt

    def test_failing_then_passing_capture_is_accepted(self):
        code, receipt = self.capture_red()
        self.assertEqual((1, "failed"), (code, receipt["status"]))
        self.capture("green-1.json")
        result = self.assert_decision("PASS", 0)
        self.assertEqual({"main-action": {"failed_on_differing_inputs": True,
                                          "differing_inputs": ["artifact.txt"]}},
                         result["sensitivity"])

    def test_template_and_gate_require_the_known_bad_attempt(self):
        generated = gate.new_report(self.contract, self.report["snapshot"], 1)
        self.assertIsNone(generated["checks"][0]["red_receipt"])
        self.capture("green-1.json")
        result = self.assert_decision("BLOCKED")
        self.assertTrue(any("known-bad" in reason for reason in result["reasons"]))
        self.assertFalse(result["sensitivity"]["main-action"]["failed_on_differing_inputs"])

    def test_check_that_passes_on_the_bad_input_is_rejected(self):
        # A weak check: the wrong artifact still satisfies it.
        code, receipt = self.capture_red(artifact="A useful-looking but wrong result\n")
        self.assertEqual((0, "passed"), (code, receipt["status"]))
        self.capture("green-1.json")
        result = self.assert_decision("BLOCKED")
        self.assertTrue(any("did not fail" in reason for reason in result["reasons"]))

    def test_failure_on_the_candidate_itself_is_not_a_known_bad_case(self):
        # The failure came from an undeclared file, not from a different input.
        (self.root / "verify_artifact.py").write_text(
            "from pathlib import Path\nassert not Path('flag').exists()\n")
        (self.root / "flag").write_text("x")
        code, receipt = self.capture_red(artifact=GOOD)
        self.assertEqual((1, "failed"), (code, receipt["status"]))
        (self.root / "flag").unlink()
        self.capture("green-1.json")
        result = self.assert_decision("BLOCKED")
        self.assertTrue(any("own inputs" in reason for reason in result["reasons"]))

    def test_timeout_is_not_a_demonstrated_failure(self):
        self.contract["command_checks"]["main-action"].update(
            argv=[sys.executable, "-c", "import time; time.sleep(5)"], timeout_seconds=0.05)
        code, receipt = self.capture_red()
        self.assertEqual((1, "timed_out"), (code, receipt["status"]))
        self.refresh()
        result = self.assert_decision("BLOCKED")
        self.assertTrue(any("did not fail by exit code" in r for r in result["reasons"]))

    def test_known_bad_attempt_must_use_the_same_frozen_command(self):
        original = copy.deepcopy(self.contract["command_checks"]["main-action"])
        self.contract["command_checks"]["main-action"]["argv"] = [sys.executable, "-c", "raise SystemExit(1)"]
        self.capture_red()
        self.contract["command_checks"]["main-action"] = original
        self.capture("green-1.json")
        self.assert_decision("INVALID", 2)

    def test_replaced_known_bad_log_blocks(self):
        self.capture_red()
        self.capture("green-1.json")
        (self.root / "red-1.json.stderr").write_text("Replaced output\n")
        self.refresh()
        self.assert_decision("BLOCKED")

    def test_known_bad_reference_must_be_tracked_test_evidence(self):
        self.capture_red()
        self.capture("green-1.json")
        cases = [("unknown", lambda: self.report["checks"][0].update(red_receipt="absent")),
                 ("kind", lambda: self.report["evidence"]["red"].update(kind="source"))]
        for label, edit in cases:
            with self.subTest(label):
                saved = copy.deepcopy(self.report)
                edit()
                self.assert_decision("BLOCKED")
                self.report = saved

    def test_passing_receipt_cannot_serve_as_its_own_known_bad_case(self):
        self.capture("green-1.json")
        self.report["checks"][0]["red_receipt"] = "capture"
        self.assert_decision("BLOCKED")

    def test_field_is_schema_3_and_names_frozen_commands(self):
        original = copy.deepcopy(self.contract)
        both = ["artifact.txt", "verify_artifact.py"]
        for value in ({"absent": ["artifact.txt"]}, ["main-action"], "main-action",
                      {"main-action": []}, {"main-action": ["other.txt"]},
                      {"main-action": both}, {"main-action": ["artifact.txt", "artifact.txt"]}):
            with self.subTest(value=value):
                self.contract = copy.deepcopy(original)
                self.contract["sensitivity_checks"] = value
                self.rehash_contract()
                self.assert_decision("INVALID", 2)

    def test_changed_test_between_attempts_is_rejected(self):
        # An always-failing test, swapped for an always-passing one, proves nothing.
        (self.root / "verify_artifact.py").write_text("raise SystemExit(1)\n")
        code, receipt = self.capture_red()
        self.assertEqual((1, "failed"), (code, receipt["status"]))
        (self.root / "verify_artifact.py").write_text("print('always ok')\n")
        self.capture("green-1.json")
        result = self.assert_decision("BLOCKED")
        self.assertTrue(any("outside those under test" in r for r in result["reasons"]))
        self.assertEqual(["artifact.txt", "verify_artifact.py"],
                         result["sensitivity"]["main-action"]["differing_inputs"])

    def test_unlisted_known_bad_reference_is_reported(self):
        self.contract["sensitivity_checks"] = {}
        self.rehash_contract()
        self.capture("green-1.json")
        self.report["checks"][0]["red_receipt"] = "capture"
        result = self.assert_decision("PASS", 0)
        self.assertTrue(any("red_receipt ignored" in w for w in result["warnings"]))

    def test_malformed_known_bad_receipt_is_named(self):
        self.capture_red()
        self.capture("green-1.json")
        (self.root / "red-1.json").write_text("[1, 2]")
        self.refresh()
        result = self.assert_decision("BLOCKED")
        self.assertTrue(any("known-bad receipt" in r for r in result["reasons"]))

    def test_reviewers_are_told_which_inputs_are_under_test(self):
        self.contract["bind_reviews"] = True
        packet = gate.critic_packet(self.contract, self.report["snapshot"], 1, "visual_qa",
                                    self.report["evidence"])
        self.assertEqual({"main-action": ["artifact.txt"]}, packet["sensitivity_checks"])

    def test_contracts_without_the_field_keep_their_output(self):
        del self.contract["sensitivity_checks"]
        self.rehash_contract()
        self.capture("green-1.json")
        result = self.assert_decision("PASS", 0)
        self.assertNotIn("sensitivity", result)
        self.assertNotIn("red_receipt",
                         gate.new_report(self.contract, self.report["snapshot"], 1)["checks"][0])


class LegacySchemaTests(unittest.TestCase):
    def test_older_schemas_reject_the_field(self):
        case = commands.baseline.GateV2Tests("test_complete_v2_candidate_passes_with_capture_limit_warning")
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.contract["sensitivity_checks"] = {}
        case.rehash_contract()
        code, result = case.run_cli()
        self.assertEqual((2, "INVALID"), (code, result["decision"]))


if __name__ == "__main__":
    unittest.main()
