# Maintaining nucleotide-count files

The exercise metadata is `exercises/practice/nucleotide-count/.meta/config.json`.
Its `files` object gives paths relative to the exercise directory:

| Role | Maintained path | Purpose |
| --- | --- | --- |
| `solution` | `src/main/java/NucleotideCounter.java` | Learner starter; keep it unsolved in a reference test run. |
| `test` | `src/test/java/NucleotideCounterTest.java` | JUnit contract tests (generated from the exercise's canonical test metadata). |
| `example` | `.meta/src/reference/java/NucleotideCounter.java` | Maintained Java reference implementation. |
| `editor` | Not declared for this exercise | Optional editor support files are checked if a future config declares them. |

The path checker reads the `files` object directly, resolves every declared
path under `exercises/practice/nucleotide-count`, and rejects missing files or
paths that escape that directory. It does not guess a file by searching its
name. Run it from the repository root:

```sh
python3 tools/course_checks/r58-t028.py
```

For an isolated reference test run and additional negative metadata fixtures,
use `python3 work/R58-T028/check.py`. The test runner copies the whole exercise
(including dotfiles) to a temporary directory and places the maintained
reference at the configured solution path. It never writes into the learner
starter. The test Java source is generated from the canonical test data; edit
that source of truth rather than hand-editing generated test cases.
