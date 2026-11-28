#!/usr/bin/env python3
"""Check nucleotide-count metadata fixtures and run all reference tests in isolation."""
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

TASK = "R58-T028"
EXERCISE = "nucleotide-count"
REPO = Path(__file__).resolve().parents[2]
EXERCISE_DIR = REPO / "exercises/practice" / EXERCISE
EVIDENCE = Path(__file__).resolve().parent
PATH_CHECK = REPO / "tools/course_checks/r58-t028.py"


def run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    path_check = run([sys.executable, str(PATH_CHECK), "--self-test"], REPO)
    (EVIDENCE / "metadata.log").write_text(path_check.stdout)
    if path_check.returncode:
        raise AssertionError("metadata checker fixtures failed; see metadata.log")
    metadata = json.loads(path_check.stdout)
    fixtures = metadata["fixtures"]
    if not all(item["passed"] for item in fixtures.values()):
        raise AssertionError("one or more invalid metadata fixtures were accepted")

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
        (EVIDENCE / "gradle.log").write_text(result.stdout)
        values = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
        for report in (scratch / "build/test-results/test").glob("TEST-*.xml"):
            root = ET.parse(report).getroot()
            for key in values:
                values[key] += int(root.attrib.get(key, 0))
        counts = {"exit_code": result.returncode, **values, "executed": values["tests"] - values["skipped"]}
        if result.returncode or counts["executed"] == 0 or values["failures"] or values["errors"]:
            raise AssertionError("reference test run failed; see gradle.log")
    if sha256(solution) != before:
        raise AssertionError("learner starter changed during scratch run")

    evidence = {
        "metadata": {"valid_config": "accepted", "invalid_fixtures": fixtures},
        "reference_tests": {"expected": "all enabled cases pass; non-zero executed count", "actual": counts},
    }
    (EVIDENCE / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
    java = run(["java", "-version"], REPO).stdout
    (EVIDENCE / "versions.txt").write_text(f"Python {sys.version}\n{java}")
    print(f"PASS: 3 invalid metadata fixtures rejected; {counts['executed']} Java tests passed")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, FileNotFoundError, KeyError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
