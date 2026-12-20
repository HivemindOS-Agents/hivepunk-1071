# exclamation-count-check

opportunity: none

Counts exclamation marks (`!`) in a text file. Stdlib only, no network.

## Run

~~~sh
python3 exclamation_count.py <file>
~~~

Example:

~~~sh
python3 exclamation_count.py notes.txt
~~~

Prints a single integer: the number of `!` characters in the file.

## Behavior

| Case | Exit code | Output |
|---|---|---|
| File exists, contains `!` | 0 | Count of `!` on stdout |
| File exists, no `!` | 0 | `0` |
| Empty file | 0 | `0` |
| File missing | 2 | Error message on stderr |
| No file argument | 2 | Usage message on stderr |

## Self-test

~~~sh
python3 self_test.py
~~~

Creates its own temporary fixtures and asserts counts and empty/missing behavior.

## Untested

Untested: binary/non-UTF-8 files (read as UTF-8, may error), very large files, filenames with special characters, and behaviour on platforms other than the host's folder-alone run. No pass is claimed here; the logged folder-alone run result is recorded by the host, not by this README.
