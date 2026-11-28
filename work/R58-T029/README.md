# R58-T029 evidence

`check.py` runs the course runner three ways: with the real reference, with a
deliberately invalid Java file, and with a test filter that selects no tests. It
asserts the expected return codes, verifies that temporary directories are
removed, and compares the learner source hash before and after all runs.

Run from the repository root with `python3 work/R58-T029/check.py`.
