# ARTIFACTS - avalanche-v4-hook-source-fetch

## Change in this commit

- self_test.py: the expected address literal in two checks
  ("address extracted from URL", "parsed address matches URL") was
  `"0x" + "0" * 39 + "a1"` (41 hex digits). It is now
  `"0x" + "0" * 38 + "a1"` (exactly 40 hex digits).
- The URL token in self_test.py and fetch_avalanche_hook_sources.py
  are unchanged.

## Verification record

- `python3 diagnose_address_checks.py` : **UNRUN**. No code execution
  was available in this step, so there is no output to paste.
- `python3 self_test.py` : **UNRUN**. Same reason. No pass is claimed.

Exact output of the two commands: none exists yet. The next
HivemindOS self-test runner run after this commit, and an owner run
of both commands in this folder, are the only evidence.

### Last runner output on record (BEFORE this edit; old self_test.py)

FAILED, 2026-12-01 03:04 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46565723036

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

This output describes the file as it was before the edit. It says
nothing about the edited file.

## Expectation (UNCONFIRMED, not a result)

If the URL token in self_test.py has exactly 40 hex digits (my
earlier manual count; unconfirmed until diagnose_address_checks.py
is run), the two URL-address checks should now agree with the
strict 40-hex extraction and the runner should report 40/40. If
diagnose_address_checks.py shows the URL token is not 40 digits,
the URL token itself would need an owner decision.

## Still true

- Hook addresses: UNKNOWN (see DATASET_CARD.md).
- Live Snowtrace: UNTESTED. Only the two inline fixture shapes are covered.
- Tested SHA: UNCONFIRMED (runner page names no revision).
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 diagnose_address_checks.py` and `python3 self_test.py`
in this folder (or read the next runner result) and paste the exact
output here.
