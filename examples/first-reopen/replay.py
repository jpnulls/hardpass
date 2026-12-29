"""Replay two synthetic repairs through the local Hardpass gate. Python 3.10+, offline."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
GATE = HERE.parents[1] / "skills/hardpass/scripts/gate.py"
ROLES = ("design", "content", "language", "visual_qa")

# Each tuple holds the task, faulty code, repair, original test and one added check.
CASES = {
    "invoice": (
        "Preserve the quantity and unit price when an invoice line is reopened.",
        "def reopen(quantity, price):\n    return price, quantity\n",
        "def reopen(quantity, price):\n    return quantity, price\n",
        """from product import reopen
quantity, price = reopen(6, 40)
if quantity * price != 240:
    raise AssertionError("total changed")
""",
        """if (quantity, price) != (6, 40):
    raise AssertionError("wrong quantity or unit price")
""",
    ),
    "addresses": (
        "Keep the shipping and billing cities in their assigned fields after every save.",
        "def save(shipping, billing):\n    return billing, shipping\n",
        "def save(shipping, billing):\n    return shipping, billing\n",
        """from product import save
original = ("Lima", "Quito")
first = save(*original)
second = save(*first)
if second != original:
    raise AssertionError("cities changed after two saves")
""",
        """if first != original:
    raise AssertionError("wrong city after the first save")
""",
    ),
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def replay(root, case, strengthened, sensitive):
    task, broken, repaired, test, extra = CASES[case]
    root.mkdir()

    def save(name, obj):
        (root / name).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")

    def cli(*args):
        command = [sys.executable, "-B", str(GATE), *args]
        result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=30)
        require(result.stdout.strip(), result.stderr)
        return json.loads(result.stdout)

    test += extra if strengthened else ""
    (root / "test_product.py").write_bytes(test.encode())
    criteria = {r: [f"c{i}" for i in range(5)] for r in ROLES}
    contract = dict(
        schema_version=3, run_id=case, threshold=9, max_rounds=None,
        visual_mode="text", required_checks=["behavior"],
        check_evidence_kinds={"behavior": ["test"]}, deliverables=["product.py"],
        criteria=criteria,
        criterion_observations={r: {k: "Synthetic approval for this replay."
                                    for k in criteria[r]} for r in ROLES},
        required_coverage=[dict(id="behavior", deliverable="product.py", description=task,
                                evidence_kinds=["test"], review_roles=list(ROLES))],
        command_checks={"behavior": dict(argv=[sys.executable, "-B", "test_product.py"],
                                         cwd=".", inputs=["product.py", "test_product.py"],
                                         timeout_seconds=20)})
    if sensitive:
        contract["sensitivity_checks"] = {"behavior": ["product.py"]}
    save("contract.json", contract)
    statuses = []
    paths = ["product.py", "test_product.py"]
    for name, source in (("before", broken), ("after", repaired)):
        (root / "product.py").write_bytes(source.encode())
        receipt = name + ".json"
        status = cli("run-check", "--root", ".", "--contract", "contract.json",
                     "--check", "behavior", "--out", receipt)["status"]
        statuses.append(status)
        paths.extend(receipt + s for s in ("", ".stdout", ".stderr"))
        if status == "failed":
            stderr = (root / (receipt + ".stderr")).read_text(encoding="utf-8")
            require("AssertionError: wrong " in stderr, stderr)
    save("snapshot.json", cli("snapshot", "--root", ".", "--paths", *paths))
    report = cli("new-report", "--contract", "contract.json", "--snapshot", "snapshot.json",
                 "--round", "1")
    report["evidence"] = {n: {"path": n + ".json", "kind": "test"} for n in ("before", "after")}
    report["coverage"][0]["evidence"] = ["after"]
    report["checks"][0].update(status="pass", evidence=["after"], command_receipt="after")
    if sensitive:
        report["checks"][0]["red_receipt"] = "before"
    for critic in report["critics"]:
        for criterion in critic["criteria"]:
            criterion.update(points=2, evidence=["after"], reason="Synthetic approval.")
    save("report.json", report)
    result = cli("check", "--root", ".", "--contract", "contract.json", "--report", "report.json")
    save("decision.json", result)
    expected = ["failed" if strengthened else "passed", "passed"]
    decision = "BLOCKED" if sensitive and not strengthened else "PASS"
    require(statuses == expected and result["decision"] == decision, (statuses, result))
    if sensitive:
        proof = result["sensitivity"]["behavior"]
        require(proof["differing_inputs"] == ["product.py"], proof)
        require(proof["failed_on_differing_inputs"] is strengthened, proof)
        if not strengthened:
            require(len(result["reasons"]) == 1 and "did not fail" in result["reasons"][0], result)
    return dict(case=case, test="field" if strengthened else "summary",
                sensitivity=sensitive, before=statuses[0], after=statuses[1],
                decision=result["decision"],
                sha256={k: hashlib.sha256(v.encode()).hexdigest() for k, v in
                        (("broken", broken), ("repair", repaired), ("test", test))})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path, help="New directory for local receipts and reports")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        base = args.keep.resolve() if args.keep else Path(tmp) / "runs"
        base.mkdir()
        rows = []
        for name in CASES:
            for stronger in (False, True):
                for enabled in (False, True):
                    folder = f"{name}-{'field' if stronger else 'summary'}-{'on' if enabled else 'off'}"
                    row = replay(base / folder, name, stronger, enabled)
                    if enabled:
                        require(rows[-1]["sha256"] == row["sha256"], "Inputs differ across gate modes")
                    rows.append(row)
                    print(folder, row["before"], row["after"], row["decision"])
        output = json.dumps(rows, indent=2) + "\n"
        (base / "results.json").write_text(output, encoding="utf-8")
        require(json.loads((HERE / "results.json").read_text(encoding="utf-8")) == rows,
                "Replay differs from the published results")


if __name__ == "__main__":
    main()
