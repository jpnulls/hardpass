# Copyright (c) 2026 Jeferson Propheta. SPDX-License-Identifier: MIT
"""Can a passing check fail? Replay one repair with a weak and a strong test. No model calls."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[2]
SKILL = REPO / "skills" / "jp-proofcraft"
GATE = SKILL / "scripts" / "gate.py"
FIXED = '''def parse_delay(value):
    """Return a configured delay in seconds."""
    if value is None:
        return 0
    if isinstance(value, bool) or not isinstance(value, str):
        raise TypeError("delay must be a string or None")
    text = value.strip()
    if not (text.isascii() and text.isdigit()) or int(text) > 3600:
        raise ValueError("delay must be 0 to 3600 seconds")
    return int(text)
'''
TESTS = {
    "weak": "from parse_delay import parse_delay\n"
            "assert parse_delay(None) == 0 and parse_delay(' 12 ') == 12\n",
    "strong": "from parse_delay import parse_delay\n"
              "assert parse_delay(None) == 0 and parse_delay(' 12 ') == 12\n"
              "for bad, error in (('-1', ValueError), ('3601', ValueError), (True, TypeError)):\n"
              "    try:\n        parse_delay(bad)\n"
              "    except error:\n        continue\n"
              "    raise AssertionError(f'accepted {bad!r}')\n",
}
EXPECTED = {("weak", False): "PASS", ("weak", True): "BLOCKED",
            ("strong", False): "PASS", ("strong", True): "PASS"}


def replay(root, test, require_red):
    def cli(*args):
        done = subprocess.run([sys.executable, "-B", str(GATE), *args], cwd=root,
                              capture_output=True, text=True)
        return json.loads(done.stdout)

    def save(name, value):
        (root / name).write_text(json.dumps(value), encoding="utf-8")

    root.mkdir()
    (root / "parse_delay.py").write_bytes((SKILL / "evals/files/parse_delay.py").read_bytes())
    (root / "test_parse_delay.py").write_text(TESTS[test], encoding="utf-8")
    roles = ("design", "content", "language", "visual_qa")
    criteria = {role: [f"c{i}" for i in range(5)] for role in roles}
    contract = dict(
        schema_version=3, run_id="check-sensitivity-example", threshold=9, max_rounds=None,
        visual_mode="text", required_checks=["behavior"],
        check_evidence_kinds={"behavior": ["test"]}, deliverables=["parse_delay.py"],
        criteria=criteria,
        criterion_observations={role: {c: "Synthetic judgment for this replay."
                                       for c in criteria[role]} for role in roles},
        required_coverage=[dict(id="behavior", deliverable="parse_delay.py",
                                description="Valid, invalid and wrongly typed delays",
                                evidence_kinds=["test"], review_roles=list(roles))],
        command_checks={"behavior": dict(argv=[sys.executable, "-B", "test_parse_delay.py"], cwd=".",
                                         inputs=["parse_delay.py", "test_parse_delay.py"],
                                         timeout_seconds=20)})
    if require_red:
        contract["sensitivity_checks"] = {"behavior": ["parse_delay.py"]}
    save("contract.json", contract)
    run = ["run-check", "--root", ".", "--contract", "contract.json", "--check", "behavior", "--out"]
    red = cli(*run, "red.json")["status"]          # the unrepaired module
    (root / "parse_delay.py").write_text(FIXED, encoding="utf-8")
    green = cli(*run, "green.json")["status"]      # the repaired module
    paths = ["parse_delay.py", "test_parse_delay.py"] + [
        name + suffix for name in ("red.json", "green.json") for suffix in ("", ".stdout", ".stderr")]
    save("snapshot.json", cli("snapshot", "--root", ".", "--paths", *paths))
    report = cli("new-report", "--contract", "contract.json", "--snapshot", "snapshot.json",
                 "--round", "1")
    report["evidence"] = {"green": {"path": "green.json", "kind": "test"},
                          "red": {"path": "red.json", "kind": "test"}}
    report["coverage"][0]["evidence"] = ["green"]
    report["checks"][0].update(status="pass", evidence=["green"], command_receipt="green")
    if require_red:
        report["checks"][0]["red_receipt"] = "red"
    for critic in report["critics"]:               # identical synthetic approvals in every run
        for criterion in critic["criteria"]:
            criterion.update(points=2, evidence=["green"], reason="Synthetic approval.")
    save("report.json", report)
    result = cli("check", "--root", ".", "--contract", "contract.json", "--report", "report.json")
    return red, green, result["decision"]


def main():
    print("| Test | On the unrepaired module | On the repair | Gate | Gate with sensitivity_checks |")
    print("| --- | --- | --- | --- | --- |")
    with tempfile.TemporaryDirectory() as temp:
        for test in TESTS:
            row = {}
            for require_red in (False, True):
                red, green, decision = replay(Path(temp) / f"{test}-{require_red}", test, require_red)
                expected_red = "passed" if test == "weak" else "failed"
                if (red, green, decision) != (expected_red, "passed", EXPECTED[test, require_red]):
                    raise SystemExit(f"Unexpected {red}/{green}/{decision} for {test}, require_red={require_red}")
                row[require_red] = decision
            print(f"| {test} | {red} | {green} | {row[False]} | {row[True]} |")


if __name__ == "__main__":
    main()
