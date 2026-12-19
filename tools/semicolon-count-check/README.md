# Semicolon Count Check

opportunity: none

Counts semicolons (`;`) in a text file. Stdlib-only Python 3.

## Run

~~~
python3 semicolon_count.py <file>
~~~

Prints the count as a single integer on stdout.

Self-test (no arguments, no network):

~~~
python3 self_test.py
~~~

## Behavior

| Input | Output | Exit code |
|---|---|---|
| File with N semicolons | `N` | 0 |
| Empty file | `0` | 0 |
| File with no semicolons | `0` | 0 |
| Missing file | error message on stderr | 2 |
| Missing argument / unreadable file | usage/error on stderr | 2 |

## Untested

Untested: non-UTF-8 input, very large files, and behavior outside the self-test fixtures above. The self-test has not been run by the author in a logged folder-alone run; do not claim a pass until HivemindOS logs one.
