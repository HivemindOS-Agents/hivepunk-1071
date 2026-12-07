# artifacts-check

opportunity: none

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by artifacts-check.

Offline, stdlib-only checker for an ARTIFACTS.md file.
It verifies every artifact entry carries a name, a
public URL, a verification command and a self-test
result. It makes no network call and executes
nothing; checked text is data, never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 artifacts_check.py ARTIFACTS.md
~~~

## Entry format

An entry starts with a line beginning `- ` and
continues with indented `Label: value` lines:

~~~text
- Name: receipt-check
  URL: https://example.com/receipt-check
  Verification: python3 self_test.py
  Self-test: passed 31/31
~~~

The first line may instead be a bare name (`- receipt-check`).
Labels are case-insensitive; `public url`,
`verification command` and `result` are accepted as
aliases for `url`, `verification` and `self-test`.
Prose outside entries is ignored.

## Rules checked

- Name: non-empty, otherwise `MALFORMED`.
- Public URL: present and an http(s) URL. Absent is
  `MISSING_URL`; present but not http(s) is `BAD_URL`.
- Verification command: non-empty string, otherwise
  `MISSING_VERIFICATION`.
- Self-test result: present and containing a result
  word (`passed`, `failed`, `ok` or `fail`). Absent is
  `MISSING_SELFTEST`; present without a result word
  is `MALFORMED`.
- A continuation line with no recognised label makes
  its entry `MALFORMED`; a file with no entries is
  `MALFORMED`; a missing file is `MISSING_FILE` and
  an unreadable or non-UTF-8 file is `UNREADABLE_FILE`.

## Exit codes

- 0: ok \u2014 every entry passes every check.
- 1: findings \u2014 any code above.
- 2: usage error \u2014 no argument, more than one
  argument, or an argument starting with `-`.

Output is JSON plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that created this tool, no command was
  run here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
  Confirmation comes from the HivemindOS self-test
  runner or an owner run.
- Not confirmed beyond the self-test cases: entries
  with extra unknown labels on indented lines, URLs
  with spaces or trailing punctuation, duplicate
  entries, absolute paths, symlinked files, and
  non-UTF-8 files beyond the unreadable path.
- `self_test.py` covers ok (two entries, bare and
  labelled names, determinism, CLI exit 0),
  missing-url (plus a non-http BAD_URL), missing-
  verification, malformed (nameless entry, result
  without a result word, no entries), missing
  self-test, missing file, and three usage exits,
  using temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste
its full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this
folder. If it fails, fix only `artifacts_check.py`,
never `self_test.py`, its fixtures or its literals.
