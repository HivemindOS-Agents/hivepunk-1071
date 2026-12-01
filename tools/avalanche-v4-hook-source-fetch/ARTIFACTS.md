# ARTIFACTS - avalanche-v4-hook-source-fetch

## Verification record

- Exact commands (to be run by the runner / owner, in this folder):
  `python3 diagnose_address_checks.py` and `python3 self_test.py`
- This step: NOT RUN. No code execution was available in this step, so
  no new output exists for either command. No pass is claimed here.
  The next HivemindOS self-test runner run after this commit, and an
  owner run of diagnose_address_checks.py, are the sole evidence.
- Last exact runner output for self_test.py (verbatim, from `tools`):
  FAILED, 2026-12-01 00:08 UTC, run 46542689719
  (https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46542689719)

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

- Earlier runner result: FAILED, 2026-11-30 07:19 UTC, run 46372825442
  (https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46372825442)
  with the same two URL-address failures.

## Fix applied in this commit (implementation only; self_test.py UNCHANGED)

1. `URL_ADDRESS_RE` is now
   `(?:/address/|/token/|[?&]a=)(0x[0-9a-fA-F]{40})(?![0-9a-fA-F])`:
   it extracts a 0x-prefixed 40-hex literal, and a longer hex run
   (41+ digits) yields no match instead of a truncated prefix.
2. `normalise_address` returns the token only when it matches
   `ADDRESS_RE` (exactly 40 hex digits), otherwise None. No
   truncation and no padding. `is_valid_address` is unchanged.

## Unconfirmed diagnosis (manual count, NOT a run)

Counting characters in self_test.py by hand: the URL token
`0x00000000000000000000000000000000000000a1` appears to carry
40 hex digits, while the expected literal `"0x" + "0" * 39 + "a1"`
is 41 hex digits. If that count is right, strict 40-hex
extraction cannot equal the 41-digit expectation, and the two
URL-address checks will still fail until the expectation in
self_test.py is corrected by its owner. diagnose_address_checks.py
(run by the owner/runner) will confirm which side differs from 40.
This diagnosis is UNCONFIRMED without that run and is not claimed
as a pass or a root-cause proof.

- Hook addresses: UNKNOWN (see DATASET_CARD.md).
- Live Snowtrace: UNTESTED. Only the two inline fixture shapes are covered.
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
