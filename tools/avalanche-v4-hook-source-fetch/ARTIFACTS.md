# ARTIFACTS - avalanche-v4-hook-source-fetch

## Change in this commit

- **fetch_avalanche_hook_sources.py: address_from_url replaced with
  third method.** Unquote the URL, scan left to right for '0x'
  followed by exactly 40 hex digits, require a non-alphanumeric
  character or string edge on both sides (so 39, 41 or glued-on
  text is rejected whole, never truncated), return original case.
- All other fetch behaviour unchanged.
- self_test.py, its fixtures and diagnose_address_checks.py untouched.

## Verification record (THIS commit's code)

- `python3 diagnose_address_checks.py` : **UNRUN**. Hive Compute
  listed no capabilities, so no run service is available. No real
  stdout or exit code can be captured here. **No pass claimed.**
- `python3 self_test.py` : **UNRUN**. Same reason: no real stdout
  or exit code can be captured here. **No pass claimed.**

Exact stdout / exit codes for this commit: none yet. Only a run of
these two commands in this folder, or the next HivemindOS runner run
on this commit, is evidence.

### Runner output on record for the previous commit

40/40 checks passed, 2026-12-01 15:47 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46683297027

~~~text
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 40/40 checks passed
~~~

That run is for the previous commit's code, not this third-method
change, so it is **not** treated here as this commit's pass.

## Still true / still unknown

- Hook addresses: **UNKNOWN**.
- Live Snowtrace fetch: **UNTESTED**.
- Nothing uploaded or posted; no dataset URL exists.

## Left for the owner

Run these in `tools/avalanche-v4-hook-source-fetch/` and paste the exact
stdout and exit codes above:

~~~text
python3 diagnose_address_checks.py; echo "exit=$?"
python3 self_test.py; echo "exit=$?"
~~~
