#!/usr/bin/env python3
# Copyright (c) 2026 Jeferson Propheta. SPDX-License-Identifier: MIT
"""A repair must not pass by switching its checks off."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import diffguard

HEAD = "diff --git a/{0} b/{0}\n--- a/{0}\n+++ b/{0}\n@@ -1,3 +1,4 @@\n"


def diff(path, *lines):
    return HEAD.format(path) + "\n".join(lines) + "\n"


class DiffGuardTests(unittest.TestCase):
    def run_cli(self, text):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "change.diff"
            path.write_text(text, encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = diffguard.main([str(path)])
        return code, json.loads(output.getvalue())

    def test_clean_change_passes(self):
        code, result = self.run_cli(diff("src/total.py", " def total(rows):", "-    return 0",
                                         "+    return sum(r.cents for r in rows)"))
        self.assertEqual((0, 0), (code, result["count"]))

    def test_each_kind_is_reported_with_file_and_line(self):
        cases = {
            "skipped_test": "+  it.skip('charges once', () => {})",
            "focused_test": "+describe.only('refunds', () => {})",
            "silenced_lint_or_types": "+const row = input as any // eslint-disable-line",
            "excluded_coverage": "+    except OSError:  # pragma: no cover",
            "weakened_gate": "+        run: npm test || true",
        }
        for kind, line in cases.items():
            with self.subTest(kind):
                code, result = self.run_cli(diff("a/file.ts", " context", line))
                self.assertEqual(1, code)
                self.assertEqual(kind, result["findings"][0]["kind"])
                self.assertEqual(("a/file.ts", 2), (result["findings"][0]["file"],
                                                    result["findings"][0]["line"]))

    def test_python_and_go_markers(self):
        code, result = self.run_cli(
            diff("tests/test_pay.py", "+@pytest.mark.xfail", "+def test_refund(): ...")
            + diff("pay_test.go", "+\tt.Skip(\"flaky\")", "+\tx := 1 //nolint:errcheck"))
        self.assertEqual(1, code)
        self.assertEqual({"skipped_test", "silenced_lint_or_types"}, set(result["kinds"]))

    def test_removed_and_context_lines_do_not_match(self):
        code, result = self.run_cli(diff("tests/a.test.js", "-  it.skip('old', () => {})",
                                         "   // eslint-disable-next-line is discussed in docs",
                                         "+  it('old', () => { expect(run()).toBe(1) })"))
        self.assertEqual((0, []), (code, result["findings"]))

    def test_net_removed_assertions_are_reported_per_file(self):
        code, result = self.run_cli(diff("tests/test_sum.py", "-    assert total([1, 2]) == 3",
                                         "-    assert total([]) == 0", "+    total([1, 2])"))
        self.assertEqual(1, code)
        self.assertEqual("removed_assertions", result["findings"][0]["kind"])
        code, _ = self.run_cli(diff("tests/test_sum.py", "-    assert total([1, 2]) == 3",
                                    "+    assert total([1, 2]) == 3, 'sum'"))
        self.assertEqual(0, code)

    def test_deleted_file_and_empty_diff(self):
        deleted = ("diff --git a/t.py b/t.py\n--- a/t.py\n+++ /dev/null\n@@ -1,1 +0,0 @@\n"
                   "-@pytest.mark.skip\n")
        self.assertEqual(0, self.run_cli(deleted)[0])
        self.assertEqual(0, self.run_cli("")[0])

    def test_input_that_is_not_a_diff_is_invalid(self):
        code, result = self.run_cli("it.skip('x')\n")
        self.assertEqual((2, "INVALID"), (code, result["decision"]))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(2, diffguard.main(["/nonexistent/change.diff"]))

    def test_line_numbers_follow_the_new_file(self):
        text = ("--- a/x.js\n+++ b/x.js\n@@ -10,2 +40,4 @@\n keep\n+ok()\n-gone()\n"
                "+// @ts-ignore\n keep\n")
        code, result = self.run_cli(text)
        self.assertEqual((1, 42), (code, result["findings"][0]["line"]))


if __name__ == "__main__":
    unittest.main()
