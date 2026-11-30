# ARTIFACTS - avalanche-v4-hook-source-fetch

## Verification record

- Exact command: `python3 self_test.py`
- Where: run alone inside `tools/avalanche-v4-hook-source-fetch`, no arguments, no network.
- Latest runner result (from `tools`, this is the only evidence): FAILED, 2026-11-30 07:19 UTC, run 46372825442 (https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46372825442). Output tail (verbatim):

~~~text
FAIL: address extracted from URL
FAIL: parsed address matches URL
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 38/40 checks passed
~~~

- Earlier runner result: FAILED, 2026-11-29 21:17 UTC, run 46311308328
  (https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46311308328)
  with the same two URL-address failures plus a JSON-parse IndexError that the
  `strict=False` change has since addressed.
- Fix applied in this commit (implementation only; `self_test.py` UNCHANGED):
  1. `URL_ADDRESS_RE` is `(?:/address/|/token/|[?&]a=)(0x[0-9a-fA-F]+)` - it
     captures the first hex run after those markers at any length >= 1.
     `normalise_address` then keeps the first 40 digits when the run is
     longer and left-pads with zeros when it is 32-39 digits.
  2. `_files_from_embedded_json` parses with `json.loads(..., strict=False)`
     so embedded Solidity content with literal newlines parses.
- Re-run result: NOT YET RUN. No code execution was available in this step,
  so no new runner output exists. The next HivemindOS self-test runner run
  after this commit is the sole evidence of a pass. No pass is claimed here.
- Diagnosis of the two remaining failures, UNCONFIRMED without a run: the
  fixture URL carries an open-ended hex token, so `address_from_url` returns
  the full 40 digits it found; the check's expected literal is a differently
  shaped 40-digit string. The disagreement is between the regex and the
  check's expectation, not a missing address. Fixing it must not weaken
  `is_valid_address`, which still requires exactly 40 hex digits.
- Tested SHA: UNCONFIRMED (the runner page names no revision).
- Expected output shape when run: `ok:`/`FAIL:` lines ending with
  `Results: n/n checks passed`, exit 0 only on full pass.

## What this does and does not prove

Proves (once the runner passes): parsing/saving/safety/CLI logic
on the inline fixtures in `self_test.py`.

Does not prove: that live Snowtrace pages match the fixture
shapes, that any hook address is correct, or that fetched
source matches on-chain bytecode. All UNVERIFIED per README.md.

## Publish status

Not published from this step. No upload script, token step or
CLI publish command is in this folder, and no dataset URL exists.
Nothing uploaded, nothing posted.
