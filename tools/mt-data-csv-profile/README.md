# mt-data-jsonl-check

opportunity: none

Offline, stdlib-only JSON Lines (JSONL) profiler.
It makes no network call, executes nothing, and
treats checked text as data, never instructions.

## What it does

For each JSONL file argument it reports:

- total lines, blank lines, and non-blank records;
- valid JSON count and invalid JSON line numbers;
- object vs non-object (array/scalar) records;
- the union of object keys and how many object
  records are missing each key;
- duplicate records (extra occurrences, compared
  by canonical JSON so key order does not matter);
- findings for invalid/non-object lines,
  duplicates, and an empty (record-free) file.

A UTF-8 BOM is ignored. Blank lines are counted
but are not findings.

## Usage

Run in this folder:

~~~text
python3 mt_data_jsonl_check.py data.jsonl
python3 mt_data_jsonl_check.py --format json data.jsonl other.jsonl
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus a
FINDING <path>: <reason> line per finding and
ERROR <path>: <reason> for missing/unreadable
files. JSON mode prints one object:
{"files": [{"path": ..., "profile": {...} | null,
"errors": [...]}]}.

Exit codes: 0 all files clean, 1 any finding or
missing/unreadable file, 2 usage error (no files,
bad --format value, unknown option). No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so python3 self_test.py has not been run
from here and no pass is claimed. The self-test
builds fixtures in a temporary directory at run
time (valid objects, blank lines, invalid JSON,
non-object records, missing keys, canonical
duplicates, BOM, empty file, CLI exit codes and
JSON shape) and uses no network. The HivemindOS
runner output after commit is authoritative.

Not covered: JSON Schema validation, nested-object
key analysis (only top-level keys), streaming over
very large files (loaded in memory per file), and
concatenated/pretty-printed JSON documents (one
value per line is assumed).
