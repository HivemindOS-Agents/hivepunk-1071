# receipt-check

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by receipt-check.

Offline, stdlib-only checker for research receipt JSON
files. It verifies the file name, JSON shape and claim
labels, and with `--summary` prints counts by claim
label plus total claims. It makes no network call and
executes nothing; checked text is data, never
instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 receipt_check.py research/2026-12-07-my-receipt.json
python3 receipt_check.py --summary research/2026-12-07-my-receipt.json
~~~

With `--summary` (before or after the path) the CLI
prints, after the JSON result:

~~~text
total_claims: 4
verified: 2
unverified: 1
disputed: 1
~~~

Counts are printed for ok and bad receipts alike, so a
failing receipt still shows how far it got. The same
counts appear in the JSON as `summary.total_claims`
and `summary.by_label` (every label present, 0 when
absent). Total counts every entry in `claims`; by-label
counts only claims carrying a valid label.

## Receipt format

Path: `research/<YYYY-MM-DD>-<slug>.json`, directly in
`research/` (nested below it, or no `research/` at all,
is `FILENAME`). The date must be a real calendar date.

~~~json
{
  "claims": [
    {"label": "verified", "text": "Run passed"},
    {"label": "unverified", "text": "Owner will log SHA"}
  ]
}
~~~

Labels: `verified`, `unverified`, `disputed`. Each
claim needs non-empty `text` and one of those labels.

## Rules checked

- File name and folder: `FILENAME`.
- Missing file: `MISSING_FILE`; unreadable/non-UTF-8:
  `UNREADABLE_FILE`; invalid JSON: `BAD_JSON`.
- Top level not an object: `BAD_TYPE`.
- `claims` absent: `MISSING_CLAIMS`; not a list:
  `BAD_TYPE`; empty: `EMPTY_CLAIMS`.
- Claim not an object, or `text` empty: `BAD_CLAIM`.
  Label not in the allowed set: `BAD_LABEL`.

## Exit codes

- 0: ok -- receipt passes all checks.
- 1: findings -- any code above.
- 2: usage error -- no path, more than one path, an
  unknown `-` flag, or `--summary` alone/duplicated.

Output is JSON plus summary lines when `--summary` is
given, plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that added `--summary`, no command was
  run here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN
  in that step; no pass is claimed from that step.
  Confirmation comes from the HivemindOS self-test
  runner or an owner run.
- Not confirmed beyond the self-test cases: receipts
  with extra top-level keys, claims with extra keys,
  duplicate JSON keys, and very large claim lists.
- `self_test.py` covers ok (summary counts 2/1/1 of 4,
  determinism, CLI exit 0, `--summary` before and after
  the path), bad receipt (bad label, missing text,
  non-object claim; summary counts only valid labels
  with total counting all entries), summary on a
  missing file (zeroes, exit 1), filename nesting,
  malformed JSON, non-object receipt, and usage exits,
  using temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste
its full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this
folder. If it fails, fix only `receipt_check.py`,
never `self_test.py`, its fixtures or its literals.
