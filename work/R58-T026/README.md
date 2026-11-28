# R58-T026 evidence

This task compares the maintained square-root implementation with a loop over
squared radius thresholds. `check.py` copies the exercise to a temporary
directory, enables its disabled learner tests in that copy, and runs both
implementations against the same JUnit suite. The learner starter in the
repository stays untouched.

- `reference.json` and `alternative.json`: command, return code and case counts.
- `reference.log` and `alternative.log`: complete Gradle output.
- `evidence.json`: expected and actual comparison.
- `versions.txt`: Python and Java versions used.
- `alternative/Darts.java`: distinct experimental implementation.

Run from the repository root with `python3 work/R58-T026/check.py`.
