#!/usr/bin/env python3
"""Compare the maintained darts reference and a distinct squared-distance approach."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = "R58-T026"
EXERCISE = "darts"
REPO = Path(__file__).resolve().parents[2]
EXERCISE_DIR = REPO / "exercises/practice" / EXERCISE
EVIDENCE = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_command(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)


def run_suite(candidate: Path | None, label: str) -> dict:
    config = json.loads((EXERCISE_DIR / ".meta/config.json").read_text())
    files = config["files"]
    solution = EXERCISE_DIR / files["solution"][0]
    reference = EXERCISE_DIR / files["example"][0]
    before = sha256(solution)
    with tempfile.TemporaryDirectory(prefix=f"{TASK}-") as temp:
        scratch = Path(temp) / EXERCISE
        shutil.copytree(EXERCISE_DIR, scratch)
        # Exercism keeps learner cases disabled by default. Enable them in the
        # throwaway copy so this comparison covers every curated boundary case.
        for relative_test in files.get("test", []):
            test_path = scratch / relative_test
            test_path.write_text(re.sub(r"(?m)^\s*@Disabled(?:\([^\n]*\))?\s*\n", "", test_path.read_text()))
        source = candidate or reference
        shutil.copy2(source, scratch / files["solution"][0])
        result = run_command(["./gradlew", "test", "--no-daemon"], scratch)
        report_files = list((scratch / "build/test-results/test").glob("TEST-*.xml"))
        tests = failures = errors = skipped = 0
        for report in report_files:
            root = ET.parse(report).getroot()
            tests += int(root.attrib.get("tests", 0))
            failures += int(root.attrib.get("failures", 0))
            errors += int(root.attrib.get("errors", 0))
            skipped += int(root.attrib.get("skipped", 0))
        report = {
            "task": TASK, "exercise": EXERCISE, "candidate": label,
            "command": "./gradlew test --no-daemon", "exit_code": result.returncode,
            "tests": tests, "failures": failures, "errors": errors, "skipped": skipped,
            "executed": tests - skipped,
            "output": result.stdout,
        }
        (EVIDENCE / f"{label}.log").write_text(result.stdout)
        if result.returncode or tests - skipped == 0 or failures or errors:
            raise AssertionError(f"{label} test run failed; see {label}.log")
        if sha256(solution) != before:
            raise AssertionError("learner starter changed during scratch run")
        (EVIDENCE / f"{label}.json").write_text(json.dumps({k: v for k, v in report.items() if k != "output"}, indent=2) + "\n")
        return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, help="alternative Darts.java to compare")
    args = parser.parse_args()
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    versions = [sys.version, run_command(["java", "-version"], REPO).stdout]
    (EVIDENCE / "versions.txt").write_text("Python " + versions[0] + "\nJava:\n" + versions[1])
    reference = run_suite(None, "reference")
    candidate = args.candidate or EVIDENCE / "alternative/Darts.java"
    if not candidate.is_file():
        raise FileNotFoundError(f"alternative implementation missing: {candidate}")
    alternative = run_suite(candidate.resolve(), "alternative")
    assert reference["executed"] == alternative["executed"] > 0
    summary = {
        "input": "All enabled tests in exercises/practice/darts/src/test/java/DartsTest.java",
        "expected": "Reference and squared-distance alternative both pass the same non-zero test set.",
        "actual": {"reference": reference["executed"], "alternative": alternative["executed"], "failures": 0},
    }
    (EVIDENCE / "evidence.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"PASS: reference and alternative each passed {reference['executed']} tests")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, FileNotFoundError, KeyError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
