#!/usr/bin/env python3
# Copyright (c) 2026 Jeferson Propheta. SPDX-License-Identifier: MIT
"""Report added lines in a unified diff that silence or weaken a check.

Reads a diff from a file path or standard input. Standard library only; it runs
no command. Markdown, reStructuredText and AsciiDoc files are skipped, and some patterns apply only to the file
types where they mean a weakened check. `--allow FILE` names reviewed exceptions
(file, kind and reason, tab-separated); they are reported but do not fail. A match is a lead for a reviewer, not proof
of a defect: a skip can be justified, and a weakened check can be worded in a
way this list does not know. It cannot tell whether the diff it was given is
the whole change. Exit 0 with no finding, 1 with findings, 2 on
unreadable input.
"""
from __future__ import annotations

import json
import re
import sys

SHELL = r"(?:\.(?:sh|bash|zsh|ya?ml|toml|cfg|ini|mk)|(?:^|/)(?:Makefile|Dockerfile|Jenkinsfile|Procfile|package\.json|tox\.ini)[^/]*|(?:^|/)\.husky/[^/]+|(?:^|/)(?:bin|scripts|ci)/[^/.]+)$"
TS = r"\.(?:ts|tsx|mts|cts)$"
PROSE = re.compile(r"\.(?:md|mdx|rst|adoc)$", re.I)
# kind -> [(pattern, file filter or None)]
RULES = {
    "skipped_test": [(p, None) for p in (
        r"\b(?:it|test|describe|context)\.skip\(", r"(?<![\w.])x(?:it|describe|test)\(",
        r"@pytest\.mark\.(?:skip|skipif|xfail)", r"@unittest\.skip", r"\bpytest\.skip\(",
        r"\bt\.Skip(?:f|Now)?\(", r"@Disabled\b", r"@Ignore\b", r"#\[ignore\]",
        r"\.todo\(", r"\bskipTest\(", r"\braise\s+(?:unittest\.)?SkipTest\b")],
    "focused_test": [(p, None) for p in (
        r"\b(?:it|test|describe|context)\.only\(", r"(?<![\w.])f(?:it|describe)\(")],
    "silenced_lint_or_types": [(p, None) for p in (
        r"eslint-disable", r"@ts-ignore", r"@ts-nocheck", r"@ts-expect-error", r"#\s*noqa\b",
        r"#\s*type:\s*ignore", r"pylint:\s*disable", r"//\s*nolint", r"#!?\[allow\(",
        r"@SuppressWarnings", r"rubocop:disable", r"biome-ignore")] + [(r"\bas any\b", TS)],
    "excluded_coverage": [(p, None) for p in (
        r"pragma:\s*no cover", r"istanbul ignore", r"c8 ignore")],
    "weakened_gate": [(p, SHELL) for p in (
        r"--no-verify\b", r"continue-on-error:\s*true", r"\|\|\s*true\b", r"--passWithNoTests\b",
        r"allow_failure:\s*true", r"--force\b.*\bpush\b|\bpush\b.*--force\b")] + [
        (r"\"skipLibCheck\":\s*true", r"\.json[c5]?$"), (r"\"strict\":\s*false", r"\.json[c5]?$")],
}
COMPILED = {kind: [(re.compile(p), re.compile(f) if f else None) for p, f in rules]
            for kind, rules in RULES.items()}
TEST_FILE = re.compile(r"(?:^|/)(?:tests?|spec|__tests__)/|(?:^|/)test_[^/]*$|[._-](?:test|spec)\.[^/.]+$|_test\.[^/.]+$"
                       r"|(?:^|/)tests?\.[^/.]+$|(?:^|/)[A-Z]\w*Tests?\.[^/.]+$|(?:^|/)Test[A-Z]\w*\.[^/.]+$")
ASSERTION = re.compile(r"\bassert\w*\b|\bexpect\s*\(|\.should\b|\brequire\.\w+\s*\(|\bverify\s*\(")
HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
EPOCH = re.compile(r"\t(?:1970-01-01|1969-12-31) ")


def header_path(rest):
    """Path from a '---' or '+++' header: drop a diff -u timestamp, undo git's C-style quoting."""
    rest = rest.split("\t", 1)[0].strip()
    if len(rest) >= 2 and rest[0] == rest[-1] == '"':
        body = rest[1:-1]
        try:
            raw = re.sub(rb"\\([0-7]{3})", lambda m: bytes([int(m.group(1), 8)]), body.encode("utf-8"))
            rest = re.sub(r'\\(["\\])', r"\1", raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            rest = body
    return rest


def scan(text):
    """Return findings for added lines. Headers are read only outside a hunk."""
    findings, path, old_path, line_number, balance = [], None, None, 0, {}
    old_left = new_left = 0
    for raw in text.splitlines():
        # Hunk content is always prefixed, so these two can only be structure.
        if raw.startswith("diff --git ") or raw.startswith("@@ "):
            old_left = new_left = 0
        if old_left <= 0 and new_left <= 0:
            match = HUNK.match(raw)
            if match:
                old_left = int(match.group(1) or 1)
                line_number, new_left = int(match.group(2)), int(match.group(3) or 1)

            elif raw.startswith("--- "):
                source = header_path(raw[4:])
                old_path = None if source == "/dev/null" else re.sub(r"^[ab]/", "", source)
            elif raw.startswith("+++ "):
                target = header_path(raw[4:])
                # diff -N marks a deleted file with its path and an epoch timestamp, not /dev/null.
                deleted = target == "/dev/null" or bool(EPOCH.search(raw))
                path = old_path if deleted else re.sub(r"^[ab]/", "", target)
                if deleted and path and TEST_FILE.search(path) and not PROSE.search(path):
                    findings.append({"file": path, "line": None, "kind": "deleted_test_file",
                                     "text": "test file deleted"})
            continue
        if raw.startswith("\\"):
            continue
        body = raw[1:]
        if raw.startswith("+"):
            new_left -= 1
            if path and not PROSE.search(path):
                for kind, rules in COMPILED.items():
                    if any(p.search(body) and (f is None or f.search(path)) for p, f in rules):
                        findings.append({"file": path, "line": line_number, "kind": kind,
                                         "text": body.strip()[:200]})
                if TEST_FILE.search(path) and ASSERTION.search(body):
                    balance[path] = balance.get(path, 0) + 1
            line_number += 1
        elif raw.startswith("-"):
            old_left -= 1
            if path and TEST_FILE.search(path) and not PROSE.search(path) and ASSERTION.search(body):
                balance[path] = balance.get(path, 0) - 1
        else:
            old_left -= 1
            new_left -= 1
            line_number += 1
    for name, net in sorted(balance.items()):
        if net < 0:
            findings.append({"file": name, "line": None, "kind": "removed_assertions",
                             "text": f"{-net} more assertion lines removed than added"})
    return findings


def read_allowed(path):
    """Read reviewed exceptions: one `file<TAB>kind<TAB>reason` per line; # starts a comment.

    Each line waives one finding. Two skips in one file need two lines.
    """
    allowed = []
    with open(path, encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = [part.strip() for part in line.split("\t")]
            if len(parts) != 3 or not all(parts):
                raise ValueError(f"Allow file line {number} needs file, kind and reason, tab-separated")
            allowed.append(parts)
    return allowed


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        allowed = []
        if "--allow" in argv:
            index = argv.index("--allow")
            if index + 1 >= len(argv):
                raise ValueError("--allow needs a file")
            allowed = read_allowed(argv[index + 1])
            argv = argv[:index] + argv[index + 2:]
        if len(argv) > 1:
            raise ValueError("Usage: diffguard.py [DIFF_FILE] [--allow EXCEPTIONS_FILE]")
        if argv:
            with open(argv[0], encoding="utf-8", errors="replace") as stream:
                text = stream.read()
        else:
            text = sys.stdin.read()
        if not any(line.startswith("+++ ") for line in text.splitlines()):
            raise ValueError("Input is empty or not a unified diff; nothing was checked")
        findings = scan(text)
    except (OSError, ValueError) as error:
        print(json.dumps({"decision": "INVALID", "errors": [str(error)]}))
        return 2
    accepted, remaining = [], []
    for item in findings:
        match = next((entry for entry in allowed if entry[:2] == [item["file"], item["kind"]]), None)
        if match:
            allowed.remove(match)
            accepted.append(dict(item, reason=match[2]))
        else:
            remaining.append(item)
    findings = remaining
    kinds = sorted({item["kind"] for item in findings})
    print(json.dumps({"findings": findings, "kinds": kinds, "count": len(findings),
                      "allowed": accepted}, ensure_ascii=False))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
