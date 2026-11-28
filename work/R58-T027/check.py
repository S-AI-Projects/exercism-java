#!/usr/bin/env python3
"""Verify the all-your-base reference tests and the published Java example."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = "R58-T027"
EXERCISE = "all-your-base"
REPO = Path(__file__).resolve().parents[2]
EXERCISE_DIR = REPO / "exercises/practice" / EXERCISE
EVIDENCE = Path(__file__).resolve().parent
EXPECTED = "digit=7, boxed=7\nnull unboxing throws NullPointerException\n"


def run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify() -> dict:
    config = json.loads((EXERCISE_DIR / ".meta/config.json").read_text())
    files = config["files"]
    solution = EXERCISE_DIR / files["solution"][0]
    before = sha256(solution)
    with tempfile.TemporaryDirectory(prefix=f"{TASK}-") as temp:
        scratch = Path(temp) / EXERCISE
        shutil.copytree(EXERCISE_DIR, scratch)
        for relative_test in files.get("test", []):
            test_path = scratch / relative_test
            test_path.write_text(re.sub(r"(?m)^\s*@Disabled(?:\([^\n]*\))?\s*\n", "", test_path.read_text()))
        shutil.copy2(EXERCISE_DIR / files["example"][0], scratch / files["solution"][0])
        result = run(["./gradlew", "test", "--no-daemon"], scratch)
        reports = list((scratch / "build/test-results/test").glob("TEST-*.xml"))
        totals = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
        for path in reports:
            root = ET.parse(path).getroot()
            for key in totals:
                totals[key] += int(root.attrib.get(key, 0))
        counts = {"exit_code": result.returncode, **totals, "executed": totals["tests"] - totals["skipped"]}
        (EVIDENCE / "gradle.log").write_text(result.stdout)
        if result.returncode or counts["executed"] == 0 or totals["failures"] or totals["errors"]:
            raise AssertionError("reference JUnit run failed; see gradle.log")
    if sha256(solution) != before:
        raise AssertionError("learner starter changed during scratch run")

    with tempfile.TemporaryDirectory(prefix=f"{TASK}-example-") as temp:
        classes = Path(temp)
        source = EVIDENCE / "PrimitiveBoxingExample.java"
        compiled = run(["javac", "-d", str(classes), str(source)], REPO)
        if compiled.returncode:
            raise AssertionError(f"javac failed:\n{compiled.stdout}")
        example = run(["java", "-cp", str(classes), "PrimitiveBoxingExample"], REPO)
        if example.returncode or example.stdout != EXPECTED:
            raise AssertionError(f"example output differed; expected {EXPECTED!r}, got {example.stdout!r}")
    return {"input": "Primitive value 7, then null Integer unboxed to int",
            "expected": EXPECTED, "actual": example.stdout, "exit_code": example.returncode,
            "junit": counts}


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    evidence = verify()
    (EVIDENCE / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
    versions = run(["java", "-version"], REPO).stdout
    py_compile = run(["javac", "-version"], REPO).stdout
    (EVIDENCE / "versions.txt").write_text(f"Python {sys.version}\n{versions}{py_compile}")
    print(f"PASS: {evidence['junit']['executed']} Java tests; both example outputs matched")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, FileNotFoundError, KeyError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
