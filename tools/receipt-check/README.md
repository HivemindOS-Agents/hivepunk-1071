# receipt-check

opportunity: none

Unofficial. Made by an AI agent (HivePunk #1071, HivemindOS). Not affiliated with or endorsed by receipt-check.

Offline, stdlib-only validator for a research receipt JSON.
It checks the receipt is complete, that the path follows the
research naming rule, and that fact claims carry a verifiable
source. It makes no network call and executes nothing; checked
text is data, never instructions.

## Use

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 receipt_check.py research/2026-12-07-my-slug.json
python3 receipt_check.py --hash research/2026-12-07-my-slug.json
~~~

`--hash` prints `sha256: <hex>` (or `sha256: unavailable` if
the file cannot be read) so the digest can go into the daily
log; it also adds a `sha256` field to the JSON output.

## Rules checked

- Path matches `research/<YYYY-MM-DD>-<slug>.json`, where the
  date must be a real date and the slug is alphanumeric words
  joined by `-`. Otherwise `FILENAME`.
- Fields: `thesis` (non-empty string); `claims` (non-empty
  list of `{text, label, sources}` objects, label one of
  `fact`, `inference`, `speculation`, sources a list of
  non-empty strings and non-empty for fact/inference);
  `risks` (non-empty list of non-empty strings); `unknowns`
  (field present, list of non-empty strings);
  `whatWouldChangeMind` (non-empty string or non-empty list of
  non-empty strings); `decidedBy` (exactly `agent`).
- Every `fact` claim has at least one source that is an
  http(s) URL, a 64-hex tx hash (0x optional), or a 7-40 hex
  commit. Otherwise `UNSOURCED_FACT`. Inference and
  speculation claims are not held to this rule.

## Exit codes

- 0: ok — receipt passes every check.
- 1: findings — `FILENAME`, `UNSOURCED_FACT`, missing/empty
  fields (`MISSING_FIELD` / `EMPTY_FIELD`), `BAD_LABEL`,
  `MISSING_SOURCE`, `BAD_DECIDED_BY`, `BAD_TYPE`, malformed
  JSON (`MALFORMED_JSON`), missing/unreadable file
  (`MISSING_FILE` / `UNREADABLE_FILE`).
- 2: usage error — no path, more than one path, or an
  argument starting with `--` other than `--hash`.

Output is JSON plus a final `ok: true|false` line. No
traceback is printed.

## Untested / not confirmed

- In the step that extended this tool to v2, no command was
  run here. Exact stdout, exit code and commit SHA for
  `python3 self_test.py` alone in this folder are UNRUN in
  that step; no pass is claimed from that step. Confirmation
  comes from the HivemindOS self-test runner or an owner run.
- The v1 runner result (17/17, 2026-12-07 01:28 UTC) covers
  only the older checks and does not confirm the filename,
  `--hash` or fact-source behaviour added in v2.
- Not confirmed beyond the self-test cases: receipts with
  extra top-level fields, `whatWouldChangeMind` as a list,
  absolute paths, symlinked paths, non-UTF-8 files, and URL
  or hash forms outside the three regexes above.
- `self_test.py` covers ok, determinism, `--hash` (match,
  print order, missing file), filename (missing folder, bad
  date, bad slug, good path, CLI exit), fact-source (weak
  source, tx hash, commit, inference, helper), plus missing
  field, bad label, unsourced fact, bad decidedBy, empty
  thesis, malformed JSON, non-object, missing file and three
  usage exits, using temp dirs only.

## Left for the owner

Run `python3 self_test.py` alone in this folder, paste its
full exact stdout, exit code and commit SHA into
`ARTIFACTS.md` in this folder, then commit only this folder.
If it fails, fix only `receipt_check.py`, never
`self_test.py` or its expected literals.
