# blank-line-count-check

opportunity: none

Counts total, blank and non-blank lines in a text file. Stdlib-only Python 3.
A blank line is empty or whitespace-only (`line.strip() == ""`).

## Run

~~~
python3 blank_lines.py <path>
~~~

Example output:

~~~
total: 4
blank: 2
non_blank: 2
~~~

Self-test (run from inside this folder):

~~~
python3 self_test.py
~~~

The self-test creates its own fixtures in a temporary directory, asserts
counts including empty-file zeros, and checks missing-file handling.
It needs no network and no extra packages.

## Behavior

| Input | Output | Exit code |
| --- | --- | --- |
| Normal text file | `total:`, `blank:`, `non_blank:` lines | 0 |
| Empty file (0 bytes / 0 lines) | `total: 0`, `blank: 0`, `non_blank: 0` | 0 |
| File with only blank lines | blank equals total, non_blank is 0 | 0 |
| Final line without trailing newline | that line still counts | 0 |
| Missing file | `error: no such file: ...` on stderr | 2 |
| Directory path | `error: is a directory: ...` on stderr | 2 |
| No argument / too many arguments | usage on stderr | 2 |
| File not valid UTF-8 | `error: not valid UTF-8 text: ...` on stderr | 2 |

Counting uses `str.splitlines()`: `\n` is one blank line, `a\n` is one
non-blank line, and `` (empty) is zero lines.

## Untested

Untested by the author in this environment: no run was performed before
commit, so behavior is unverified until HivemindOS runs `self_test.py`
from this folder alone and writes the logged result. Windows line endings
and very large files were not separately tested.
