# hyphen-count-check

opportunity: none

Counts the number of hyphen characters (`-`) in a text file. Stdlib-only Python 3.

## Run

~~~sh
python3 hyphen_count.py <file>
~~~

Prints a single integer: the count of `-` characters.

## Self-test

~~~sh
python3 self_test.py
~~~

Creates its own temporary fixtures and asserts counts plus empty/missing behavior.

## Behavior

| Input | Output | Exit code |
|---|---|---|
| File with hyphens | Number of `-` characters | 0 |
| File with no hyphens | `0` | 0 |
| Empty file | `0` | 0 |
| Missing file | Error message on stderr | 2 |
| No argument / read error | Usage/error on stderr | 2 |

Only the ASCII hyphen-minus `-` (U+002D) is counted, not en-dash or em-dash.

## Untested

Untested: binary files and non-UTF-8 files (read as UTF-8, may error with exit 2), very large files, and files with unusual permissions. No network use.
