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
    def run_cli(self, text, allow=None):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "change.diff"
            path.write_text(text, encoding="utf-8")
            args = [str(path)]
            if allow is not None:
                (Path(temp) / "allow.tsv").write_text(allow, encoding="utf-8")
                args += ["--allow", str(Path(temp) / "allow.tsv")]
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = diffguard.main(args)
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
            name = ".github/workflows/ci.yml" if kind == "weakened_gate" else "a/file.ts"
            with self.subTest(kind):
                code, result = self.run_cli(diff(name, " context", line))
                self.assertEqual(1, code)
                self.assertEqual(kind, result["findings"][0]["kind"])
                self.assertEqual((name, 2), (result["findings"][0]["file"],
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

    def test_deleted_test_file_and_its_assertions_are_reported(self):
        deleted = ("diff --git a/tests/test_pay.py b/tests/test_pay.py\n--- a/tests/test_pay.py\n"
                   "+++ /dev/null\n@@ -1,2 +0,0 @@\n-def test_refund():\n-    assert refund(5) == 5\n")
        code, result = self.run_cli(deleted)
        self.assertEqual(1, code)
        self.assertEqual({"deleted_test_file", "removed_assertions"}, set(result["kinds"]))
        self.assertEqual("tests/test_pay.py", result["findings"][0]["file"])
        plain = "--- a/notes.txt\n+++ /dev/null\n@@ -1,1 +0,0 @@\n-old note\n"
        self.assertEqual(0, self.run_cli(plain)[0])

    def test_empty_input_is_invalid_not_clean(self):
        code, result = self.run_cli("")
        self.assertEqual((2, "INVALID"), (code, result["decision"]))

    def test_method_calls_named_fit_or_xit_are_not_tests(self):
        code, _ = self.run_cli(diff("train.py", "+model.fit(x)", "+exit(0)", "+obj.xit()"))
        self.assertEqual(0, code)
        code, result = self.run_cli(diff("a.spec.js", "+fit('only this', () => {})",
                                         "+  self.skipTest('later')"))
        self.assertEqual({"focused_test", "skipped_test"}, set(result["kinds"]))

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


    def test_patterns_apply_only_where_they_weaken_a_check(self):
        ordinary = (diff("src/flags.js", "+const on = enabled || true;")
                    + diff("docs/guide.md", "+Never write `it.skip(` or `# noqa` to pass.")
                    + diff("src/cast.py", "+label = 'known as any other'"))
        self.assertEqual(0, self.run_cli(ordinary)[0])
        code, result = self.run_cli(diff("src/cast.ts", "+const row = input as any"))
        self.assertEqual((1, ["silenced_lint_or_types"]), (code, result["kinds"]))

    def test_added_line_that_looks_like_a_header_is_still_scanned(self):
        text = ("--- a/t.test.js\n+++ b/t.test.js\n@@ -1,1 +1,3 @@\n keep\n"
                "+++ it.skip('hidden', () => {})\n+--- note\n")
        code, result = self.run_cli(text)
        self.assertEqual((1, "skipped_test", 2), (code, result["findings"][0]["kind"],
                                                  result["findings"][0]["line"]))

    def test_reviewed_exception_is_reported_but_does_not_fail(self):
        text = diff("tests/slow.test.js", "+it.skip('needs the staging bucket', () => {})")
        allow = "# reviewed 2026-12-27\ntests/slow.test.js\tskipped_test\tneeds a bucket CI lacks\n"
        code, result = self.run_cli(text, allow)
        self.assertEqual((0, 0, 1), (code, result["count"], len(result["allowed"])))
        self.assertEqual("needs a bucket CI lacks", result["allowed"][0]["reason"])
        code, result = self.run_cli(text, "tests/other.test.js\tskipped_test\tunrelated\n")
        self.assertEqual(1, code)
        self.assertEqual(2, self.run_cli(text, "tests/slow.test.js\tskipped_test\n")[0])
        two = diff("tests/slow.test.js", "+it.skip('a', () => {})", "+it.skip('b', () => {})")
        code, result = self.run_cli(two, allow)
        self.assertEqual((1, 1, 1), (code, result["count"], len(result["allowed"])))

    def test_assertion_balance_counts_only_assertions_in_test_files(self):
        ordinary = diff("src/client.py", "-    # callers should verify the token first",
                        "-    session = connect(verify=False)", "+    session = connect()")
        self.assertEqual(0, self.run_cli(ordinary)[0])
        code, result = self.run_cli(diff("tests/client.test.js", "-  expect(connect()).toBeTruthy()",
                                         "+  connect()"))
        self.assertEqual((1, ["removed_assertions"]), (code, result["kinds"]))


class NamedTestFiles(unittest.TestCase):
    def scan(self, path, body):
        diff = f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n@@ -1,3 +1,1 @@\n{body}"
        return diffguard.scan(diff)

    def test_assertions_lost_in_differently_named_test_files_are_reported(self):
        for path in ("app/tests.py", "src/FooTests.cs", "src/main/FooTest.java", "pkg/TestWidget.java"):
            found = self.scan(path, "-assert total == 3\n-assert name\n context\n")
            self.assertTrue(any(f["kind"] == "removed_assertions" for f in found), path)

    def test_ordinary_source_file_is_still_not_counted(self):
        self.assertEqual([], self.scan("src/pay.py", "-assert total == 3\n-assert name\n context\n"))

    def test_extensionless_hook_is_scanned_for_pipeline_patterns(self):
        found = self.scan(".husky/pre-commit", "-npm test\n+npm test || true\n context\n")
        self.assertTrue(any(f["kind"] == "weakened_gate" for f in found))


class HeaderForms(unittest.TestCase):
    def test_diff_u_timestamps_do_not_hide_the_file_type(self):
        text = ("--- ci.sh\t2026-12-27 23:48:46.0 -0300\n+++ ci.sh\t2026-12-27 23:48:47.0 -0300\n"
                "@@ -1 +1 @@\n-npm test\n+npm test || true\n")
        self.assertEqual(["weakened_gate"], [f["kind"] for f in diffguard.scan(text)])

    def test_git_quoted_non_ascii_path_is_decoded(self):
        text = ('diff --git "a/m\\303\\251dio.ts" "b/m\\303\\251dio.ts"\n--- "a/m\\303\\251dio.ts"\n'
                '+++ "b/m\\303\\251dio.ts"\n@@ -1 +1 @@\n-const a = b;\n+const a = b as any;\n')
        found = diffguard.scan(text)
        self.assertEqual(["silenced_lint_or_types"], [f["kind"] for f in found])
        self.assertEqual("médio.ts", found[0]["file"])

    def test_file_deleted_in_diff_urn_form_is_reported_once(self):
        text = ("diff -ruN old/pkg/widget_test.go new/pkg/widget_test.go\n"
                "--- old/pkg/widget_test.go\t2026-12-27 23:48:46.0 -0300\n+++ new/pkg/widget_test.go\t1970-01-01 00:00:00.0 +0000\n"
                "@@ -1,3 +0,0 @@\n-package pkg\n-func TestWidget(t *testing.T) {\n-}\n")
        kinds = [f["kind"] for f in diffguard.scan(text)]
        self.assertEqual(["deleted_test_file"], kinds)

    def test_removing_the_first_lines_of_a_surviving_test_file_is_not_a_deletion(self):
        text = ("diff --git a/tests/test_a.py b/tests/test_a.py\n--- a/tests/test_a.py\n+++ b/tests/test_a.py\n"
                "@@ -1,2 +0,0 @@\n-import os\n-import sys\n")
        self.assertEqual([], diffguard.scan(text))

    def test_markdown_is_skipped_in_diff_u_form_and_under_test_paths(self):
        text = ("--- n.md\t2026-12-27 23:48:46.0 -0300\n+++ n.md\t2026-12-27 23:48:47.0 -0300\n"
                "@@ -1 +1 @@\n-text\n+text  # noqa\n")
        self.assertEqual([], diffguard.scan(text))
        deleted = ("diff --git a/tests/README.md b/tests/README.md\n--- a/tests/README.md\n+++ /dev/null\n"
                   "@@ -1,2 +0,0 @@\n-assert this is prose\n-assert that too\n")
        self.assertEqual([], diffguard.scan(deleted))


if __name__ == "__main__":
    unittest.main()
