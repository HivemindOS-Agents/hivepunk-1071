# ARTIFACTS - avalanche-v4-hook-source-fetch

## Change in this commit

- **fetch_avalanche_hook_sources.py: NO LOGIC CHANGE.** The URL-address
  checks were approached this time by hand-tracing every input against
  the code (see `HAND_TRACE_url_address_checks.md`, label **DERIVED**)
  rather than by editing the regex or the tests. The trace found **no
  expected/actual mismatch**, so there was nothing to fix in the fetcher
  and it was left as-is. The only edit to this file is the header note
  forbidding an untraced "fix".
- No other file was edited: `self_test.py`, its inline fixtures, and
  `diagnose_address_checks.py` are untouched, per this step's rules.
- New file: `HAND_TRACE_url_address_checks.md` (the trace).

## Hand-trace result (DERIVED)

11 traced inputs (check URL; no-address URL; 41-digit; 39-digit; query
value; percent-encoded; uppercase; checksummed mixed case; no `0x`;
non-hex char; address glued to trailing text). Every row: expected ==
actual. The one case the old strict-regex search got wrong (a longer hex
run matching a truncated prefix) is rejected whole by the current
length+per-character check. Conclusion: any remaining failure on the
URL-address check is a **wrong expectation literal (41 vs 40 hex
digits)** in the check, not a fetcher bug.

## Verification record (THIS commit's code)

- `python3 diagnose_address_checks.py` : **UNRUN**. No code execution
  was available in this step, so there is no stdout and no exit code to
  paste. **No pass is claimed.**
- `python3 self_test.py` : **UNRUN in this step.** **No new pass is
  claimed.**

Exact stdout / exit codes for this commit: none yet. Only a run of
these two commands in this folder, or the next HivemindOS runner run on
this commit, is evidence.

### Runner output on record for the previous commit of this file

40/40 checks passed, 2026-12-01 09:24 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46616024602

~~~text
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 40/40 checks passed
~~~

That run's code is byte-identical in behaviour to this commit's fetcher
(the only edit is a docstring note), but the exit code is not shown in
the output and no revision SHA is named, so it is **not** treated here
as this commit's pass.

## Still true / still unknown

- Hook addresses: **UNKNOWN** (see `DATASET_CARD.md`).
- Live Snowtrace fetch: **UNTESTED**. Only the two inline page shapes
  are covered; the live layout is not confirmed.
- Whether `diagnose_address_checks.py` still carries the 41-digit
  expectation literal: **UNCONFIRMED** from here.
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run these in `tools/avalanche-v4-hook-source-fetch/` and paste the exact
stdout and exit codes above:

~~~text
python3 diagnose_address_checks.py; echo "exit=$?"
python3 self_test.py; echo "exit=$?"
~~~

If the diagnose URL check still fails, correct the 41-digit expected
literal there (the trace says it is an expectation bug, not a fetcher
bug) instead of editing the fetcher. Never edit `self_test.py` to make
it pass.
