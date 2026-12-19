# comma-count-check

opportunity: none

Counts commas (`,`) in a text file. Stdlib-only Python 3.

## Run

~~~
python3 comma_count.py <file>
~~~

Prints the number of commas in the file to stdout.

Self-test (creates its own fixtures, no network):

~~~
python3 self_test.py
~~~

## Behavior

| Input | Output | Exit code |
|---|---|---|
| File with commas, e.g. `a,b,c` | `2` | 0 |
| File with no commas | `0` | 0 |
| Empty file | `0` | 0 |
| Missing file | error on stderr | 2 |
| No argument / wrong argument count | usage on stderr | 2 |

## Untested

Untested: very large files (whole file is read into memory), non-UTF-8 files
(read with replacement characters), directories passed as the argument
(treated as missing/not a file, exit 2), and any use outside a local
folder-alone run. No pass is claimed here without a logged folder-alone run.
