# mt-env-file-check

opportunity: none

Offline, stdlib-only .env profiler.
It makes no network call, executes and sources
nothing, and treats checked text as data, never
instructions. Values are never printed.

## What it does

For each .env file argument it reports:

- total lines, blank lines, and comment lines
  (a stripped line starting with `#`; a `#` inside
  a value is not a comment);
- entries (non-blank, non-comment lines) and
  valid entries (entries with no finding);
- sorted unique valid keys (a key must match
  `[A-Za-z_][A-Za-z0-9_]*`);
- missing `=` lines;
- invalid-key lines (digit start, dash, dot,
  empty key, etc.);
- empty-value lines (nothing or only whitespace
  after `=`; a quoted `\"\"` is not empty);
- duplicate keys, across `export` too (count is
  extra occurrences beyond the first, includes
  invalid non-empty keys), with a finding per
  repeat line naming the key;
- `export`-prefix lines (`export ` or a tab after
  `export`; the prefix is stripped for parsing,
  counted, and is not by itself a finding);
- whitespace findings: leading whitespace,
  trailing whitespace, and whitespace around `=`
  (space/tab before `=` on the key side or at the
  start of the value), each with line numbers.

Per-line findings appear in line order; within a
line the order is leading whitespace, whitespace
around `=`, trailing whitespace, invalid key,
empty value, duplicate key. A file with no
entries has an `empty file` finding. A value may
contain further `=` characters. A UTF-8 BOM is
ignored. `sample.env` in this folder is clean.

## Usage

Run in this folder:

~~~text
python3 mt_env_file_check.py sample.env
python3 mt_env_file_check.py --format json .env other.env
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus a
FINDING <path>: <reason> line per finding and
ERROR <path>: <reason> for missing/unreadable
files. JSON mode prints one object:
{"files": [{"path": ..., "profile": {...} | null,
"errors": [...]}]}. The profile also carries
`ok` (true exactly when there are no findings).

Exit codes: 0 all files clean, 1 any finding or
missing/unreadable file, 2 usage error (no files,
bad --format value, unknown option). No tracebacks.
Values are never echoed in text or JSON output.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so python3 self_test.py has not been run
from here and no pass is claimed. The self-test
builds fixtures in a temporary directory at run
time (clean file with comment/blank/export/quoted
empty, empty and comment-only, missing ` anyway`=
` , invalid keys, valid underscore/digit keys,
empty vs quoted-empty values, duplicates incl.
via export, leading/around-equals/trailing
whitespace, tab forms, indented comments, `#` in
values, `=` in values, BOM, mixed line numbers,
CLI text/json exit codes) and uses no network.
The HivemindOS runner output after commit is
authoritative.

Not covered: shell/dotenv parsing semantics
(quote unescaping, variable expansion, multiline
quoted values, inline comments after values),
dotenv dialects allowing `.`/`-` in keys, secret
strength or plausibility of values, and encodings
other than UTF-8/UTF-8-SIG. A whitespace-only
value is reported as both whitespace-around-`=`,
trailing whitespace, and empty value.
