#!/usr/bin/env python3
"""Run an exercise's configured reference tests in a disposable scratch copy."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


class CheckFailure(RuntimeError):
    pass


def checked_paths(exercise: Path) -> tuple[dict, list[str], list[str], str]:
    root = exercise.resolve()
    config = json.loads((root / ".meta/config.json").read_text())
    files = config.get("files")
    if not isinstance(files, dict):
        raise CheckFailure("config does not contain a files object")
    for key in ("solution", "test", "example"):
        if not isinstance(files.get(key), list) or not files[key]:
            raise CheckFailure(f"config files.{key} is missing")
    for role, paths in files.items():
        if not isinstance(paths, list):
            raise CheckFailure(f"config files.{role} must be a list")
        for raw in paths:
            target = (root / raw).resolve()
            try:
                target.relative_to(root)
            except ValueError as exc:
                raise CheckFailure(f"config files.{role} escapes exercise: {raw}") from exc
            if not target.is_file():
                raise CheckFailure(f"config files.{role} does not exist: {raw}")
    return config, files["solution"], files["test"], files["example"][0]


def run_reference(exercise: Path, reference: Path | None = None,
                  test_filter: str | None = None, temp_root: Path | None = None) -> dict:
    root = exercise.resolve()
    _, solutions, tests, example = checked_paths(root)
    original_reference = root / example
    source = reference.resolve() if reference else original_reference
    if not source.is_file():
        raise CheckFailure(f"reference file does not exist: {source}")
    with tempfile.TemporaryDirectory(prefix="r58-t029-", dir=temp_root) as temp:
        scratch = Path(temp) / root.name
        shutil.copytree(root, scratch)
        for test_path in tests:
            target = scratch / test_path
            target.write_text(re.sub(r"(?m)^\s*@Disabled(?:\([^\n]*\))?\s*\n", "", target.read_text()))
        for solution in solutions:
            shutil.copy2(source, scratch / solution)
        command = ["./gradlew", "test", "--no-daemon"]
        if test_filter:
            command += ["--tests", test_filter]
        process = subprocess.run(command, cwd=scratch, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        reports = list((scratch / "build/test-results/test").glob("TEST-*.xml"))
        counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
        for report in reports:
            suite = ET.parse(report).getroot()
            for key in counts:
                counts[key] += int(suite.attrib.get(key, 0))
        result = {"command": command, "return_code": process.returncode, **counts,
                  "executed": counts["tests"] - counts["skipped"], "output": process.stdout}
    if result["return_code"] != 0:
        raise CheckFailure(f"Gradle returned {result['return_code']}\n{process.stdout}")
    if result["failures"] or result["errors"]:
        raise CheckFailure(f"JUnit reported failures/errors\n{process.stdout}")
    if result["executed"] == 0:
        raise CheckFailure(f"zero tests executed\n{process.stdout}")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exercise", nargs="?", type=Path,
                        default=Path("exercises/practice/intergalactic-transmission"))
    parser.add_argument("--reference", type=Path, help="override the configured example in the scratch copy")
    parser.add_argument("--test-filter", help="Gradle --tests pattern; zero matching tests is an error")
    parser.add_argument("--temp-root", type=Path, help="parent directory for disposable test copies")
    args = parser.parse_args()
    try:
        result = run_reference(args.exercise, args.reference, args.test_filter, args.temp_root)
    except (CheckFailure, OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(f"PASS: executed={result['executed']} skipped={result['skipped']} command={' '.join(result['command'])}")
    print(result["output"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
