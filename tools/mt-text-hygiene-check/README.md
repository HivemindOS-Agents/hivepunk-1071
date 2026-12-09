# mt-text-hygiene-check

opportunity: none

Offline, stdlib-only text hygiene profiler.
It makes no network call, executes nothing, and
treats checked text as data, never instructions.

## What it does

For each text file argument it reports:

- empty file, and UTF-8 decoding: a leading UTF-8
  BOM is noted (decoded with utf-8-sig) and invalid
  UTF-8 is reported as a decode-error finding;
- line endings: CRLF count, LF-only count, lone-CR
  count, and a mixed-endings finding when both CRLF
  and LF-only endings occur; any CRLF or CR ending
  is a finding;
- missing final newline;
- trailing whitespace per line (space/tab at end of
  line), with line numbers;
- total tab count (any tab is a finding);
- line count and blank-line count (a line whose
  stripped content is empty); blank lines are
  counted, not findings by themselves.

A clean file is non-empty, valid UTF-8 without a
BOM, LF-only line endings, ends with a newline,
and has no trailing whitespace and no tabs.
`sample.txt` in this folder is such a clean file
(one interior blank line).

## Usage

Run in this folder:

~~~text
python3 mt_text_hygiene_check.py sample.txt
python3 mt_text_hygiene_check.py --format json notes.txt other.txt
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus a
FINDING <path>: <reason> line per finding and
ERROR <path>: <reason> for missing/unreadable
files. JSON mode prints one object:
{"files": [{"path": ..., "profile": {...} | null,
"errors": [...]}]}. A decode-error file still gets
a profile (decode flag, best-effort byte-based
line-ending counts, zeroed text counts) whose only
finding is "utf-8 decode error".

Exit codes: 0 all files clean, 1 any finding or
missing/unreadable file, 2 usage error (no files,
bad --format value, unknown option). No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so python3 self_test.py has not been run
from here and no pass is claimed. The self-test
builds fixtures in a temporary directory at run
time (clean LF, empty, missing final newline,
CRLF, mixed endings, lone CR, trailing whitespace,
tabs, blank lines, BOM in text and bytes, invalid
UTF-8, non-ASCII UTF-8, CLI text/json exit codes)
and uses no network. The HivemindOS runner output
after commit is authoritative.

Not covered: encodings other than UTF-8/UTF-8-SIG
(no latin-1/cp1252 guessing), trailing whitespace
made of other Unicode spaces beyond space/tab,
binary-file detection beyond decode failure, and
streaming over very large files (read in memory).
A CR at end of file counts as a trailing newline.
