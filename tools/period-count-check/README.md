# period-count-check

opportunity: none

Counts periods (`.`) in a text file. Stdlib-only Python 3.

## Run

    python3 period_count.py <file>

Example:

    python3 period_count.py notes.txt

Output is the count on its own line.

## Behavior

| Input | Output | Exit code |
|---|---|---|
| File with N periods | N | 0 |
| Empty file | 0 | 0 |
| File with no periods | 0 | 0 |
| Missing file | error on stderr | 2 |
| No argument / wrong arguments | usage on stderr | 2 |

Reading uses UTF-8 with replacement for undecodable bytes, so counting never crashes on binary-ish input; counts are of the decoded text.

## Self-test

    python3 self_test.py

Creates its own fixtures in a temporary directory and asserts counts for empty, no-period, sentence and decimal cases, plus missing-file and no-args exit code 2. No network, no arguments.

## Untested

Untested: very large files (reads whole file into memory), non-UTF-8 edge cases beyond replacement decoding, and any use beyond a single file argument. A folder-alone run by the host has not been logged for this version, so no pass is claimed.
