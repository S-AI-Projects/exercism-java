# R58-T030 evidence

`check.py` copies grep into a temporary directory, enables its test cases in
that copy, substitutes the maintained reference for the learner file, and
runs the full JUnit suite. It also checks that the three flag-contract cases
ran and passed, and that the learner starter's SHA-256 hash stayed unchanged.

Run from the repository root with `python3 work/R58-T030/check.py`.
