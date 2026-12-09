# md-local-link-check

opportunity: none

Offline, stdlib-only Markdown local-link checker.
It makes no network call, executes nothing, and
treats checked text as data, never instructions.

## What it does

For each Markdown file argument it reports:

- total lines and inline link/image count;
- local, external and anchor-only link counts;
- empty link targets (D22): `[]()`, `[x]()`,
  `[x]( )`, `[x](<>)` — counted once each, on
  their exact line, never also as local/external
  or as a missing target;
- empty link text (`[](other.md)`);
- missing local targets, checked against the
  file's own directory (or `--base-dir`), with
  `#fragment`, `?query` and `%XX` escapes resolved.

`test_empty_link.py` is the D22 test module for
empty targets; it runs standalone
(`python3 test_empty_link.py`) and is also run
by `self_test.py` via `test_empty_link.run_tests()`.

## Usage

Run in this folder:

~~~text
python3 md_local_link_check.py doc.md
python3 md_local_link_check.py --format json a.md b.md
python3 md_local_link_check.py --base-dir docs a.md
python3 test_empty_link.py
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
bad --format/--base-dir value, unknown option).
No tracebacks.

## Untested / not confirmed

UNRUN in the writing step: no command was executed
there, so a pass is not claimed from here; the
HivemindOS runner output after commit (exact
`python3 self_test.py` output in this folder) is
authoritative. The previous self-test referenced
a missing `test_empty_link.py`; that file is now
added, and `self_test.py` runs it unchanged in
spirit — expectations come from D22 (empty target
is a finding), not edited to force a pass.
Self-tests build fixtures in a temporary
directory at run time and use no network.

Not covered: reference-style links `[x][ref]`
and link definitions, autolinks `<http://...>`,
anchor-existence checks within a page, link
titles containing `)`, URLs containing `)`,
and encodings other than UTF-8/UTF-8-SIG.
