# mt-todo-list-check

opportunity: none

Offline, stdlib-only TODO-list profiler.
It makes no network call, executes nothing, and
treats checked text as data, never instructions.

## What it does

For each TODO file argument it reports:

- total lines, blank lines, and comment lines
  (a stripped line starting with `#`);
- items (non-blank, non-comment lines) and valid
  items (items with no finding);
- done items (`[x] ` or `[X] ` marker) and open
  items (`[ ] ` marker);
- invalid-marker lines: plain text with no
  marker, or a bracketed marker that is not
  exactly `[ ]`, `[x]` or `[X]` followed by a
  space/tab or end of line (so `[y]`, `[-]`,
  `[ ]glued` and `- task` are invalid);
- empty item text (valid marker, nothing after);
- duplicate item texts (exact stripped text,
  valid-marker non-empty items only; count is
  extra occurrences beyond the first, across
  done/open; case-differing text is not a
  duplicate), with a finding per repeat line
  naming the text;
- indentation: indented lines, tab-indented
  lines (a finding), irregular-indentation
  lines (space indent not a multiple of 2, a
  finding), and maximum indent width (leading
  whitespace expanded with tab stops of 2).

Per-line findings appear in line order; within a
line the order is tab indentation, irregular
indentation, invalid marker, empty item text,
duplicate text. A file with no items has an
`empty file` finding. A UTF-8 BOM is ignored.
`sample.txt` in this folder is clean.

## Usage

Run in this folder:

~~~text
python3 mt_todo_list_check.py sample.txt
python3 mt_todo_list_check.py --format json todo.txt other.txt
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
time (clean list with nesting, empty and
comment/blank-only, invalid markers incl. glued
and dash forms, tab after marker, empty text,
duplicates across done/open, case-sensitive
duplicates, even/odd/tab indentation, mixed
line numbers and finding order, BOM, brackets
and hashes in item text, CLI text/json exit
codes) and uses no network. The HivemindOS
runner output after commit is authoritative.

Not covered: other TODO dialects (dash/star
bullets, `TODO:`/`FIXME:` trailing annotations,
`//` comments, checkbox-plus-priority variants),
Markdown task-list nesting semantics beyond
leading-indent width, due dates/priorities, and
encodings other than UTF-8/UTF-8-SIG.
