#!/usr/bin/env python3
# Copyright (c) 2026 Jeferson Propheta. SPDX-License-Identifier: MIT
"""Report added lines in a unified diff that silence or weaken a check.

Reads a diff from a file path or standard input. Standard library only; it runs
no command and opens no other file. A match is a lead for a reviewer, not proof
of a defect: a skip can be justified, and a weakened check can be worded in a
way this list does not know. Exit 0 with no finding, 1 with findings, 2 on
unreadable input.
"""
from __future__ import annotations

import json
import re
import sys

RULES = {
    "skipped_test": (
        r"\b(?:it|test|describe|context)\.skip\(", r"\bx(?:it|describe|test)\(",
        r"@pytest\.mark\.(?:skip|skipif|xfail)", r"@unittest\.skip", r"\bpytest\.skip\(",
        r"\bt\.Skip(?:f|Now)?\(", r"@Disabled\b", r"@Ignore\b", r"#\[ignore\]",
        r"\.todo\("),
    "focused_test": (r"\b(?:it|test|describe|context)\.only\(", r"\bf(?:it|describe)\("),
    "silenced_lint_or_types": (
        r"eslint-disable", r"@ts-ignore", r"@ts-nocheck", r"@ts-expect-error", r"#\s*noqa\b",
        r"#\s*type:\s*ignore", r"pylint:\s*disable", r"//\s*nolint", r"#!?\[allow\(",
        r"@SuppressWarnings", r"rubocop:disable", r"biome-ignore", r"\bas any\b"),
    "excluded_coverage": (r"pragma:\s*no cover", r"istanbul ignore", r"c8 ignore"),
    "weakened_gate": (
        r"--no-verify\b", r"continue-on-error:\s*true", r"\|\|\s*true\b", r"--passWithNoTests\b",
        r"\"skipLibCheck\":\s*true", r"\"strict\":\s*false", r"--force\b.*\bpush\b|\bpush\b.*--force\b",
        r"allow_failure:\s*true"),
}
COMPILED = {kind: [re.compile(p) for p in patterns] for kind, patterns in RULES.items()}
ASSERTION = re.compile(r"\b(?:assert\w*|expect|should|require\.\w+|verify)\b")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def scan(text):
    findings, path, line_number, balance = [], None, 0, {}
    for raw in text.splitlines():
        if raw.startswith("+++ "):
            target = raw[4:].strip()
            path = None if target == "/dev/null" else re.sub(r"^[ab]/", "", target)
            continue
        if raw.startswith("--- ") or raw.startswith("diff ") or raw.startswith("index "):
            continue
        match = HUNK.match(raw)
        if match:
            line_number = int(match.group(1))
            continue
        if path is None:
            continue
        if raw.startswith("+"):
            body = raw[1:]
            for kind, patterns in COMPILED.items():
                if any(p.search(body) for p in patterns):
                    findings.append({"file": path, "line": line_number, "kind": kind,
                                     "text": body.strip()[:200]})
            if ASSERTION.search(body):
                balance[path] = balance.get(path, 0) + 1
            line_number += 1
        elif raw.startswith("-"):
            if ASSERTION.search(raw[1:]):
                balance[path] = balance.get(path, 0) - 1
        elif not raw.startswith("\\"):
            line_number += 1
    for name, net in sorted(balance.items()):
        if net < 0:
            findings.append({"file": name, "line": None, "kind": "removed_assertions",
                             "text": f"{-net} more assertion lines removed than added"})
    return findings


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if len(argv) > 1:
            raise ValueError("Usage: diffguard.py [DIFF_FILE]")
        if argv:
            with open(argv[0], encoding="utf-8", errors="replace") as stream:
                text = stream.read()
        else:
            text = sys.stdin.read()
        if text.strip() and not any(line.startswith("+++ ") for line in text.splitlines()):
            raise ValueError("Input is not a unified diff")
        findings = scan(text)
    except (OSError, ValueError) as error:
        print(json.dumps({"decision": "INVALID", "errors": [str(error)]}))
        return 2
    kinds = sorted({item["kind"] for item in findings})
    print(json.dumps({"findings": findings, "kinds": kinds, "count": len(findings)},
                     ensure_ascii=False))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
