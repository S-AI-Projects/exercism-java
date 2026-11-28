#!/usr/bin/env python3
"""Validate an Exercism exercise's declared file paths."""
from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path


class ConfigError(ValueError):
    pass


REQUIRED = ("solution", "test", "example")


def validate_config(exercise: Path) -> dict[str, list[str]]:
    root = exercise.resolve()
    config_path = root / ".meta/config.json"
    try:
        config = json.loads(config_path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"cannot read {config_path}: {exc}") from exc
    files = config.get("files")
    if not isinstance(files, dict):
        raise ConfigError("config must contain a files object")
    for role in REQUIRED:
        if not isinstance(files.get(role), list) or not files[role]:
            raise ConfigError(f"files.{role} must be a non-empty list")
    resolved: dict[str, list[str]] = {}
    for role, paths in files.items():
        if not isinstance(paths, list):
            raise ConfigError(f"files.{role} must be a list")
        resolved[role] = []
        for raw_path in paths:
            if not isinstance(raw_path, str) or not raw_path:
                raise ConfigError(f"files.{role} contains an invalid path")
            relative = Path(raw_path)
            if relative.is_absolute():
                raise ConfigError(f"files.{role} path must be relative: {raw_path}")
            target = (root / relative).resolve()
            try:
                target.relative_to(root)
            except ValueError as exc:
                raise ConfigError(f"files.{role} path escapes exercise directory: {raw_path}") from exc
            if not target.is_file():
                raise ConfigError(f"files.{role} path does not exist: {raw_path}")
            resolved[role].append(target.relative_to(root).as_posix())
    return resolved


def self_test() -> dict:
    valid_files = {
        "solution": ["src/main/java/Example.java"],
        "test": ["src/test/java/ExampleTest.java"],
        "example": [".meta/src/reference/java/Example.java"],
    }
    fixtures = {
        "missing-reference": ("example", "does not exist"),
        "missing-test": ("test", "does not exist"),
        "outside-exercise": ("example", "escapes exercise directory"),
    }
    outcomes = {}
    with tempfile.TemporaryDirectory(prefix="r58-t028-fixtures-") as temp:
        base = Path(temp)
        for name, (bad_role, expected_error) in fixtures.items():
            exercise = base / name
            files = {role: list(paths) for role, paths in valid_files.items()}
            for role, paths in valid_files.items():
                for relative in paths:
                    target = exercise / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text("fixture\n")
            if name == "outside-exercise":
                files[bad_role] = ["../../outside.java"]
            else:
                files[bad_role] = ["missing/NotThere.java"]
            config_path = exercise / ".meta/config.json"
            config_path.parent.mkdir(parents=True, exist_ok=True)
            config_path.write_text(json.dumps({"files": files}))
            actual_error = ""
            try:
                validate_config(exercise)
            except ConfigError as exc:
                actual_error = str(exc)
            passed = expected_error in actual_error
            outcomes[name] = {"expected": expected_error, "actual": actual_error, "passed": passed}
            if not passed:
                raise AssertionError(f"{name} fixture: expected {expected_error!r}, got {actual_error!r}")
    return outcomes


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("exercise", nargs="?", type=Path,
                        default=Path("exercises/practice/nucleotide-count"))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    result = {"exercise": args.exercise.as_posix(), "resolved_files": validate_config(args.exercise)}
    if args.self_test:
        result["fixtures"] = self_test()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
