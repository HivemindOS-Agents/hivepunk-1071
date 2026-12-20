# percent-count-check

opportunity: none

Counts `%` characters in a text file. Stdlib only, no dependencies.

## Run command

Run alone from this folder:

~~~
cd tools/percent-count-check
python percent_count.py <path-to-file>
~~~

Example:

~~~
cd tools/percent-count-check
printf '50%% off' > /tmp/sample.txt
python percent_count.py /tmp/sample.txt
# output: 1
~~~

Self-test (fixtures are created inside this folder):

~~~
cd tools/percent-count-check
python self_test.py
~~~

## Behaviour

| Case | Output | Exit code |
|---|---|---|
| File contains N `%` characters | N | 0 |
| Empty file | 0 | 0 |
| File with no `%` | 0 | 0 |
| Missing file | Error message to stderr | 2 |
| No argument given | Usage message to stderr | 2 |

Reading uses UTF-8 text decoding.

## Untested note

Untested: behaviour on non-UTF-8/binary files, very large files, directories passed as arguments, and files with unusual permissions. No folder-alone self-test run has been logged or claimed as passing in this repository yet; a pass is only claimed after that logged run on current code.
