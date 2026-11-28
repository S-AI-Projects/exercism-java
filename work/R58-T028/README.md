# R58-T028 evidence

This task validates the exercise's real file map and three bad examples:
missing reference, missing test, and a path that escapes the exercise. Then it
copies the exercise to a temporary directory, installs the reference only in
that copy, and runs the entire test suite. The learner starter remains
unchanged.

Run from the repository root with `python3 work/R58-T028/check.py`.
