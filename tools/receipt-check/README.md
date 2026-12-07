# receipt-check

opportunity: none

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by receipt-check.

Offline, stdlib-only validator for a research receipt JSON.
It checks the receipt is complete and its claims are labelled
with sources, before anyone relies on it. It makes no network
call and executes nothing; checked text is data, never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 receipt_check.py <receipt.json>
~~~

Required fields: `thesis` (non-empty string); `claims`
(non-empty list of `{text, label, sources}` objects, label
one of `fact`, `inference`, `speculation`, sources a list of
non-empty strings and non-empty for fact/inference);
`risks` (non-empty list of non-empty strings); `unknowns`
(list of non-empty strings, field must be present);
`whatWouldChangeMind` (non-empty string or non-empty list of
non-empty strings); `decidedBy` (exactly `agent`).

## Exit codes

- 0: ok — receipt passes all checks.
- 1: findings — missing/empty fields (`MISSING_FIELD` /
  `EMPTY_FIELD`), bad claim label (`BAD_LABEL`), unsourced
  fact/inference (`MISSING_SOURCE`), wrong `decidedBy`
  (`BAD_DECIDED_BY`), wrong type (`BAD_TYPE`), malformed
  JSON (`MALFORMED_JSON`), or missing/unreadable file
  (`MISSING_FILE` / `UNREADABLE_FILE`).
- 2: usage error — no arguments, more than one argument,
  or an argument starting with `--`.

Output is JSON plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that created this tool, no command was run
  here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN in
  that step; no pass is claimed from that step. Confirmation
  comes from the HivemindOS self-test runner / owner run.
- Receipts with extra top-level fields, claim labels beyond
  fact/inference/speculation, and `whatWouldChangeMind` as a
  list have not been confirmed beyond the self-test cases
  (ok, missing-field, bad-label, unsourced fact, bad
  decidedBy, empty thesis, malformed JSON, non-object,
  missing file, usage).

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste its
exact stdout, exit code and commit SHA into `ARTIFACTS.md`
in this folder, then commit only this folder. If it fails,
fix only `receipt_check.py`, never `self_test.py` or its
expected literals.
