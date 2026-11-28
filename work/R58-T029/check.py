#!/usr/bin/env python3
"""Exercise the isolated runner's passing, failing, and zero-test paths."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TASK = "R58-T029"
REPO = Path(__file__).resolve().parents[2]
EXERCISE = REPO / "exercises/practice/intergalactic-transmission"
TOOL = REPO / "tools/course_checks/r58-t029.py"
EVIDENCE = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=REPO, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    config = json.loads((EXERCISE / ".meta/config.json").read_text())
    learner_files = [EXERCISE / path for path in config["files"]["solution"]]
    hashes_before = {path.relative_to(REPO).as_posix(): sha256(path) for path in learner_files}

    cases = {}
    with tempfile.TemporaryDirectory(prefix=f"{TASK}-harness-") as temp:
        temp_root = Path(temp)
        failure_reference = temp_root / "DeliberatelyFailing.java"
        failure_reference.write_text("public class IntergalacticTransmission { this is deliberately not Java }\n")

        scenarios = {
            "reference": [sys.executable, str(TOOL), "--temp-root", str(temp_root)],
            "failing-reference": [sys.executable, str(TOOL), "--temp-root", str(temp_root),
                                  "--reference", str(failure_reference)],
            "empty-selection": [sys.executable, str(TOOL), "--temp-root", str(temp_root),
                                "--test-filter", "NoSuchTestClass"],
        }
        expected_success = {"reference": True, "failing-reference": False, "empty-selection": False}
        for name, command in scenarios.items():
            result = run(command)
            expected = expected_success[name]
            passed = (result.returncode == 0) == expected
            if name == "reference":
                match = re.search(r"PASS: executed=(\d+)", result.stdout)
                passed = passed and bool(match) and int(match.group(1)) > 0
            if not passed:
                (EVIDENCE / f"{name}.log").write_text(result.stdout)
                raise AssertionError(f"{name} had exit code {result.returncode}; see log")
            cases[name] = {"expected_exit_success": expected, "actual_return_code": result.returncode,
                           "expected": "non-zero executed count" if name == "reference" else "non-zero exit",
                           "actual": result.stdout.splitlines()[0] if result.stdout else ""}
            (EVIDENCE / f"{name}.log").write_text(result.stdout)
            remaining = [path for path in temp_root.iterdir()
                         if path.is_dir() and path.name.startswith("r58-t029-")]
            if remaining:
                raise AssertionError(f"runner left temporary paths behind: {remaining}")

    hashes_after = {path.relative_to(REPO).as_posix(): sha256(path) for path in learner_files}
    if hashes_before != hashes_after:
        raise AssertionError("learner file hashes changed")
    evidence = {"scenarios": cases, "learner_hashes_before": hashes_before,
                "learner_hashes_after": hashes_after, "hashes_match": hashes_before == hashes_after}
    (EVIDENCE / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
    java = run(["java", "-version"])
    (EVIDENCE / "versions.txt").write_text(f"Python {sys.version}\n{java.stdout}")
    print("PASS: reference succeeds, failing reference and zero-test selection fail; learner hash unchanged")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, FileNotFoundError, KeyError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
