# mt-jsonl-profile

opportunity: none

Offline, stdlib-only JSONL profiler.
It makes no network call, executes nothing, and
treats checked text as data, never instructions.

## What it does

For each JSONL file argument it reports:

- total lines and blank lines;
- records (non-blank lines), valid JSON lines
  and invalid JSON line numbers;
- object records vs non-object records
  (arrays, strings, numbers, booleans, null);
- union of object keys (sorted) and, per key,
  how many object records are missing it;
- duplicate records (canonical JSON with
  sorted keys, so key order and spacing do not
  matter; count is extra occurrences);
- findings in order: per line in line order
  (invalid JSON, non-object record), then a
  duplicate-records finding, then `empty file`
  when there are no records.

A UTF-8 BOM is ignored and CRLF works.
`sample.jsonl` in this folder is clean.

## Usage

Run in this folder:

~~~text
python3 mt_jsonl_profile.py sample.jsonl
python3 mt_jsonl_profile.py --format json data.jsonl other.jsonl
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

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so python3 self_test.py has not been run
from here and no pass is claimed. The self-test
builds fixtures in a temporary directory at run
time (clean objects, empty and blank-only,
invalid JSON, non-object scalars/arrays,
duplicate records incl. key-order variants,
missing keys, BOM, nested values, CRLF, CLI
text/json exit codes) and uses no network. The
HivemindOS runner output after commit is
authoritative.

Not covered: pretty-printed multi-line JSON,
JSON5/comments/trailing commas, schema or type
validation of values, streaming large files
(the whole file is read into memory), and
encodings other than UTF-8/UTF-8-SIG.
