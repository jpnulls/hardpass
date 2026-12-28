#!/usr/bin/env python3
# Copyright (c) 2026 Jeferson Propheta. SPDX-License-Identifier: MIT
"""A score may drop only for a defect someone else can reproduce."""
import unittest

import test_command_gate as commands


class DefectBoundTests(unittest.TestCase):
    run_cli = commands.CommandGateTests.run_cli
    assert_decision = commands.CommandGateTests.assert_decision
    rehash_contract = commands.CommandGateTests.rehash_contract
    capture = commands.CommandGateTests.capture
    refresh = commands.CommandGateTests.refresh

    def setUp(self):
        commands.CommandGateTests.setUp(self)
        self.contract["defect_bound_scores"] = True
        self.rehash_contract()
        self.capture("green-1.json")
        self.critic = self.report["critics"][0]
        self.cid = self.critic["criteria"][0]["id"]
        self.ref = self.critic["criteria"][0]["evidence"][0]

    def finding(self, **extra):
        base = dict(severity="minor", location="artifact.txt line 1", problem="Observed problem",
                    criteria=[self.cid], user_impact="A reader is misled", repair_check="Line 1 states the total")
        base.update(extra)
        return base

    def test_unchanged_valid_report_still_passes(self):
        self.assert_decision("PASS", 0)

    def test_lower_score_without_any_finding_is_invalid(self):
        self.critic["criteria"][0]["points"] = 1.5
        result = self.assert_decision("INVALID", 2)
        self.assertIn("below 2 without a defect finding", str(result))

    def test_preference_cannot_lower_a_score(self):
        self.critic["criteria"][0]["points"] = 1.5
        self.critic["findings"] = [self.finding(kind="preference")]
        self.assert_decision("INVALID", 2)

    def test_preference_cannot_be_major(self):
        self.critic["findings"] = [self.finding(kind="preference", severity="major")]
        self.critic["criteria"][0]["points"] = 1
        self.assert_decision("INVALID", 2)

    def test_finding_without_kind_is_invalid(self):
        self.critic["findings"] = [self.finding()]
        self.assert_decision("INVALID", 2)

    def test_defect_needs_evidence_and_check(self):
        self.critic["criteria"][0]["points"] = 1.5
        self.critic["findings"] = [self.finding(kind="defect", evidence=[])]
        self.assert_decision("INVALID", 2)
        self.critic["findings"] = [self.finding(kind="defect", evidence=["nowhere"])]
        self.assert_decision("INVALID", 2)

    def test_minor_defect_lowers_score_and_gate_revises(self):
        self.critic["criteria"][0]["points"] = 0
        self.critic["findings"] = [self.finding(kind="defect", evidence=[self.ref])]
        self.assert_decision("REVISE", 1)

    def test_major_defect_waits_for_reproduction(self):
        self.critic["criteria"][0]["points"] = 1
        self.critic["findings"] = [self.finding(kind="defect", severity="major", evidence=[self.ref])]
        result = self.assert_decision("BLOCKED", 1)
        self.assertIn("awaits a controller reproduction", str(result))

    def test_reproduced_major_defect_revises(self):
        self.critic["criteria"][0]["points"] = 1
        self.critic["findings"] = [self.finding(kind="defect", severity="major", evidence=[self.ref])]
        self.report["finding_checks"] = [dict(role=self.critic["role"], finding=0, status="reproduced",
                                              evidence=[self.ref], note="Line 1 lacks the total")]
        self.assert_decision("REVISE", 1)

    def test_unreproduced_major_defect_goes_back_to_its_critic(self):
        self.critic["criteria"][0]["points"] = 1
        self.critic["findings"] = [self.finding(kind="defect", severity="major", evidence=[self.ref])]
        self.report["finding_checks"] = [dict(role=self.critic["role"], finding=0, status="not_reproduced",
                                              evidence=[self.ref], note="Line 1 does state the total")]
        result = self.assert_decision("BLOCKED", 1)
        self.assertIn("return it to its critic", str(result))

    def test_unreproduced_minor_defect_also_blocks(self):
        self.critic["criteria"][0]["points"] = 1.5
        self.critic["findings"] = [self.finding(kind="defect", evidence=[self.ref])]
        self.report["finding_checks"] = [dict(role=self.critic["role"], finding=0, status="not_reproduced",
                                              evidence=[self.ref], note="Line 1 does state the total")]
        result = self.assert_decision("BLOCKED", 1)
        self.assertIn("return it to its critic", str(result))

    def test_each_confirmation_must_identify_one_defect_unambiguously(self):
        self.critic["criteria"][0]["points"] = 1.5
        self.critic["findings"] = [self.finding(kind="defect", evidence=[self.ref]),
                                   self.finding(kind="preference")]
        check = dict(role=self.critic["role"], finding=0, status="reproduced",
                     evidence=[self.ref], note="Line 1 lacks the total")
        denied = dict(check, status="not_reproduced", note="Line 1 has the total")
        for entries in ([denied, check], [check, denied], [check, check],
                        [dict(check, finding=-1)], [dict(check, finding=1)],
                        [dict(check, finding=2)]):
            with self.subTest(entries=entries):
                self.report["finding_checks"] = entries
                self.assert_decision("INVALID", 2)
        self.report["finding_checks"] = [denied]
        self.assert_decision("BLOCKED", 1)
        self.report["finding_checks"] = [check]
        self.assert_decision("PASS", 0)

    def test_field_needs_schema_three_boolean(self):
        self.contract["defect_bound_scores"] = "yes"
        self.rehash_contract()
        self.assert_decision("INVALID", 2)


if __name__ == "__main__":
    unittest.main()
