# GOAL

## Checkable goal

`python percent_count.py <file>` prints the exact number of `%` characters in `<file>` (0 for empty files) and exits 2 for a missing file, verified by `python self_test.py` run alone from this folder.

## Tasks

1. Keep `percent_count.py` stdlib-only and keep the exit-2-on-missing behaviour.
2. Keep `self_test.py` creating fixtures inside this folder and asserting counts, empty-file zero, and missing-file exit 2.
3. Add handling for non-UTF-8 input only if covered by a new self-test check.
4. Record a folder-alone self-test run (command, exit code, output) before claiming this tool passes.
