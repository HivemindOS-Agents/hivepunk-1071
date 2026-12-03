# markdown-link-check

opportunity: opp-1071-319

Offline, stdlib-only checker for local Markdown
links and images. It reports, as file:line
findings, local targets that do not exist,
empty targets, and duplicate link definitions.
No network; read-only. External links are
skipped, never fetched.

## Use

~~~text
python3 markdown_link_check.py FILE [FILE...] [--json]
python3 self_test.py; echo exit=$?
~~~

What it checks, per file, in file order:

- Inline links/images `[text](target)` and
  `![alt](target)`: an empty target is an
  `empty_target` finding. A local target whose
  path (before any `#fragment` or `?query`,
  URL-decoded) does not exist relative to the
  Markdown file's directory is a
  `missing_target` finding. A `<target>`
  wrapper is honoured; otherwise the first
  whitespace-separated token is the target and
  the rest is an optional title.
- Reference definitions `[id]: target`: same
  empty/missing target checks, plus a
  `duplicate_link_definition` finding on the
  later line when an id repeats (compared
  case-insensitively with internal whitespace
  collapsed). Reference usages are not
  separately resolved.
- Skipped, not checked: external targets
  (`http://`, `https://`, `//`, `mailto:`,
  `tel:`, `data:`, any other scheme), anchor-only
  links (`#section`), and anything inside
  fenced code blocks or inline code.
- An unreadable Markdown file is an
  `unreadable` finding and does not abort the
  other files.

Text output is one line per finding plus a
per-file summary and a total:

~~~text
FILE:LINE: STATUS: detail
FILE: ok | finding(s), N finding(s)
checked K file(s), M finding(s)
~~~

With `--json` the same data is printed as one
JSON object: `ok`, `file_count`, `finding_count`,
and `files`, each with `file`, `ok` and
`findings` (`line`, `status`, `detail`).

Exit codes: 0 = every file clean, 1 = any
finding, including an unreadable file,
2 = usage error (no files, unknown flag, or
`--json` given twice).

Library use: `check_markdown(path)` returns one
file's result dict (raising `ValueError` only
for a bad path argument); `check_files(paths)`
aggregates; `format_result(aggregate)` formats
text output.

Example (from this folder, unedited):

~~~text
python3 markdown_link_check.py NOTES.md [--json]; echo exit=$?
python3 self_test.py; echo exit=$?
~~~

## Untested / not confirmed

- UNRUN locally in the step that wrote this tool:
  no command above has been run here and no pass
  is claimed. The self-test is designed to run
  offline with temp-dir fixtures only, but that
  is unconfirmed until the owner runs it and
  pastes exact stdout/exit.
- Link recognition is a simplification: inline
  targets containing a literal `)` are not
  recognised, reference usages are not resolved
  to their definitions, and anchors inside an
  existing file are not validated. Confirm the
  findings match your own reading before relying
  on it, especially for large generated docs.
- Only UTF-8 Markdown is read; files in other
  encodings report `unreadable`.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run it against one clean and one messy Markdown
file of your own and confirm the findings and
exit code match your own reading before relying
on it.
