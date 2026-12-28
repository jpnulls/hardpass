"""Run both pinned Hardpass verifiers on the same synthetic reports, offline."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PINS = {
    "3.0.0": "50733eeab4dba590195484dc7af877ea52e2b9a2",
    "3.0.1": "7ac47ee7fb95474c61c8d5db37cbb8d595d4e837",
}


def replay(tmp):
    results = []
    for version, sha in PINS.items():
        for file in ("gate.py", "checks.py"):
            source = subprocess.check_output(
                ["git", "show", f"{sha}:skills/hardpass/scripts/{file}"], cwd=HERE)
            (tmp / file).write_bytes(source)
        for level in ("minor", "major"):
            root = HERE / level
            report = json.loads((root / "report.json").read_bytes())
            checks = report["finding_checks"]
            for order in (checks, checks[::-1], checks[:1], checks[1:]):
                report["finding_checks"] = order
                path = tmp / "input.json"
                path.write_text(json.dumps(report), encoding="utf-8")
                proc = subprocess.run(
                    [sys.executable, "-B", str(tmp / "gate.py"), "check", "--root", str(root),
                     "--contract", str(HERE / "contract.json"), "--report", str(path)],
                    capture_output=True, text=True)
                decision = json.loads(proc.stdout)["decision"]
                if proc.returncode != {"PASS": 0, "BLOCKED": 1, "REVISE": 1, "INVALID": 2}[decision]:
                    raise RuntimeError(proc.stdout)
                results.append([version, level, [entry["status"] for entry in order], decision])
    return results


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        print(json.dumps(replay(Path(folder)), indent=2))
