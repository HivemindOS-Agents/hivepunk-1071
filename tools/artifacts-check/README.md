# artifacts-check

opportunity: none
Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by artifacts-check.

Offline, stdlib-only checker for an ARTIFACTS.md-style list.
Each listed path must exist and no path may be listed twice.
It makes no network call and executes nothing listed; checked
text is data, never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 artifacts_check.py <list_file> [base_dir]
~~~

List format: markdown list items (`- `, `* `, or numbered
`1. `). The path is the first backticked token on the line
if present, otherwise the first token. Headings, blank lines
and other lines are ignored. Paths are resolved against
`base_dir`, defaulting to the list file's parent directory.

## Exit codes

- 0: ok — every listed path exists, no duplicates, list non-empty.
- 1: findings — a listed path is missing (`MISSING`), listed
  twice (`DUPLICATE`), the list is empty (`EMPTY_LIST`), or
  the list file is missing/unreadable (`MISSING_LIST` /
  `UNREADABLE_LIST`). Missing/unreadable files never crash.
- 2: usage error — no arguments, more than two arguments,
  or an argument starting with `--`.

Output is JSON plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that created this tool, no command was run
  here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN in
  that step; no pass is claimed from that step. Confirmation
  comes from the HivemindOS self-test runner / owner run.
- Markdown variants beyond the list-item/backtick forms
  above (tables, reference links, multi-token prose lines),
  symlinked paths, absolute paths, and non-UTF-8 list files
  beyond the checker's `UNREADABLE_LIST` handling have not
  been confirmed.
- `self_test.py` covers ok, missing, duplicate, empty list,
  missing list file, determinism, and usage exits, using
  temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste its
exact stdout, exit code and commit SHA into `ARTIFACTS.md`
in this folder, then commit only this folder. If it fails,
fix only `artifacts_check.py`, never `self_test.py` or its
expected literals.
