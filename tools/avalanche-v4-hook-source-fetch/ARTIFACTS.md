# ARTIFACTS - avalanche-v4-hook-source-fetch

## Change in this commit

- fetch_avalanche_hook_sources.py ONLY (self_test.py, fixtures and
diagnose_address_checks.py unchanged): address_from_url now uses
a different method from the prior strict-regex attempt.
  - Removed URL_ADDRESS_RE regex search entirely.
  - New _tokens_from_url parses the URL with urllib.parse.urlparse,
    takes each whole path segment and each query value as a
    candidate, and keeps only whole candidates passing
    _is_exact_address_token: length exactly 42 chars, 0x prefix,
    and every remaining character a hex digit (checked by set
    membership, not a pattern search). Original case preserved;
    no truncation or padding, so a 41-digit run yields no token.
- All other fetch/parse/save/CLI behaviour unchanged.

## Verification record (THIS commit's code)

- `python3 diagnose_address_checks.py` : **UNRUN**. No code
execution was available in this step, so there is no stdout or
exit code to paste. No pass is claimed.
- `python3 self_test.py` : **UNRUN**. Same reason. Exit code:
none exists for this code.

Exact stdout / exit codes for the new code: none yet. Only a
run of these two commands in this folder (or the next
HivemindOS self-test runner run on this commit) is evidence.

### Prior runner output on record (BEFORE this refactor)

Passed, 2026-12-01 06:12 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46588541013
on the strict-regex code with the corrected 40-digit expected
literal:

~~~text
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 40/40 checks passed
~~~

This describes the code before this refactor. It does NOT prove
the new urlparse-based extraction passes; that is UNRUN above.

## Expectation (UNCONFIRMED, not a result)

If the urlparse segment method behaves as designed, the two
URL-address checks (address extracted from URL; parsed address
matches URL) should agree with the 40-digit URL token in
self_test.py and the runner should report 40/40. This is a
prediction, not output.

## Still true

- Hook addresses: UNKNOWN (see DATASET_CARD.md).
- Live Snowtrace: UNTESTED. Only the two inline fixture shapes are covered.
- Tested SHA: UNCONFIRMED (runner page names no revision).
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run `python3 diagnose_address_checks.py` and `python3 self_test.py`
in this folder (or read the next runner result) and paste the
exact stdout and exit codes here.
