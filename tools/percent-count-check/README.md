# percent-count-check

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

## Offline-primitive note

`percent_count.py` uses only allowed imports (`sys`, `pathlib`) and contains no `subprocess`, `sys.path`, `sys.executable`, `unlink` or `rmdir` usage. The runner's banned-import hits for subprocess, sys.path, sys.executable, unlink and rmdir are in `self_test.py`, which was not edited in the repair step that forbade editing it. That file needs a separate authorised rewrite to pass the offline-primitive check.

## Untested note

Untested: behaviour on non-UTF-8/binary files, very large files, directories passed as arguments, and files with unusual permissions. This README does not claim a self-test pass; the result of the runner's folder-alone run on the current code is written by HivemindOS into SELFTEST_OUTPUT.md in this folder, and that file is the place to check.
