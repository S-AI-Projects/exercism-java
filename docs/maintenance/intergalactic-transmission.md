# Running intergalactic-transmission reference tests

Run the focused isolated check from the repository root:

```sh
python3 tools/course_checks/r58-t029.py
```

The runner reads `solution`, `test`, and `example` paths from
`exercises/practice/intergalactic-transmission/.meta/config.json`. It copies the
whole exercise, including dotfiles, to a temporary directory, puts the
maintained `.meta/src/reference/java/IntergalacticTransmission.java` at the
configured learner source path in that copy, then runs `./gradlew test`. JUnit
XML reports supply the executed, skipped, failed and errored counts. A child
failure or zero executed tests gives the runner a non-zero exit status, and the
temporary copy is removed after each run.

The learner file at
`exercises/practice/intergalactic-transmission/src/main/java/IntergalacticTransmission.java`
is never used as a destination for the reference and stays unsolved. Python 3,
a JDK compatible with the Gradle build, and network access for the first Gradle
dependency download are needed. `python3 work/R58-T029/check.py` also exercises
failure and zero-test cases and verifies the learner-file hash stays the same.
