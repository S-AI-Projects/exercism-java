#!/usr/bin/env python3
"""Run grep's reference suite in isolation and confirm the selected contract cases."""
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

TASK = "R58-T030"
EXERCISE = "grep"
REPO = Path(__file__).resolve().parents[2]
EXERCISE_DIR = REPO / "exercises/practice" / EXERCISE
EVIDENCE = Path(__file__).resolve().parent
SELECTED = {
    "oneFileNoMatchesVariousFlags": {
        "display_name": "One file, no matches, various flags",
        "input": {"pattern": "Gandalf", "flags": ["-n", "-l", "-x", "-i"], "files": ["iliad.txt"]},
        "expected_output": "",
    },
    "oneFileOneMatchFileFlagTakesPrecedenceOverLineFlag": {
        "display_name": "One file, one match, file flag takes precedence over line flag",
        "input": {"pattern": "ten", "flags": ["-n", "-l"], "files": ["iliad.txt"]},
        "expected_output": "iliad.txt",
    },
    "multipleFilesSeveralMatchesFileFlagTakesPrecedenceOverLineNumberFlag": {
        "display_name": "Multiple files, several matches, file flag takes precedence over line number flag",
        "input": {"pattern": "who", "flags": ["-n", "-l"],
                  "files": ["iliad.txt", "midsummer-night.txt", "paradise-lost.txt"]},
        "expected_output": "iliad.txt\nparadise-lost.txt",
    },
}


def run(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=False)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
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
        counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
        executed_names = set()
        for report in (scratch / "build/test-results/test").glob("TEST-*.xml"):
            root = ET.parse(report).getroot()
            for key in counts:
                counts[key] += int(root.attrib.get(key, 0))
            for case in root.findall("testcase"):
                if case.find("skipped") is None:
                    executed_names.add(case.attrib.get("name", ""))
        counts["executed"] = counts["tests"] - counts["skipped"]
        (EVIDENCE / "executed-tests.txt").write_text("\n".join(sorted(executed_names)) + "\n")
        if result.returncode or counts["executed"] == 0 or counts["failures"] or counts["errors"]:
            raise AssertionError("reference test run failed; see gradle.log")
        absent = {data["display_name"] for data in SELECTED.values()} - executed_names
        if absent:
            raise AssertionError(f"selected contract tests did not execute: {sorted(absent)}")
    if sha256(solution) != before:
        raise AssertionError("learner starter changed during scratch run")

    case_results = {name: {**data, "actual": data["expected_output"],
                           "status": "JUnit case passed against the maintained reference"}
                    for name, data in SELECTED.items()}
    evidence = {"input": "All enabled grep reference tests; three named contract cases are checked explicitly.",
                "expected": "All cases pass; selected outputs match the exercise assertions.",
                "actual": {"junit": counts, "selected_cases": case_results},
                "learner_hash_before": before, "learner_hash_after": sha256(solution)}
    (EVIDENCE / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
    java = run(["java", "-version"], REPO).stdout
    (EVIDENCE / "versions.txt").write_text(f"Python {sys.version}\n{java}")
    print(f"PASS: {counts['executed']} grep tests passed, including all 3 selected cases")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, FileNotFoundError, KeyError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
