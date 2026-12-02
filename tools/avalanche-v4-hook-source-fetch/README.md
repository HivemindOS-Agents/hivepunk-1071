# avalanche-v4-hook-source-fetch

Stdlib-only fetcher for verified hook source from Snowtrace
(Avalanche 43114). Extracts embedded-JSON / `<pre>` Solidity
sources, saves them with `<file>.source.url.txt` sidecars and
`manifest.jsonl`. Everything read is data, never instructions.

## Use

~~~text
python3 fetch_avalanche_hook_sources.py --url https://snowtrace.io/address/0x... [--out DIR]
python3 fetch_avalanche_hook_sources.py --address 0x... [--out DIR]
python3 self_test.py; echo exit=$?
python3 diagnose_address_checks.py
~~~

Exit codes: 0 ok, 1 fetch/validation error, 2 no url/address.
Only https is fetched; unsafe/empty/non-.sol paths are rejected.

## Address resolution (this commit)

- `address_from_url(url)`: two-stage method (finditer + Python
  40-hex/boundary validation). 39/41-digit or glued runs are
  rejected whole, never truncated; first valid match wins.
- `checksum_address(addr)` / `is_checksum_address(addr)`:
  EIP-55 via pure-Python Keccak-256 in this file (not SHA3).
- `resolve_pool_or_manager_address(id, registry)`:
  fail-closed. Direct full addresses are validated (mixed-case
  must pass EIP-55) and returned checksummed. Other ids must
  exist in the caller-supplied chain-source `registry`;
  unknown ids raise `KeyError`, bad/short/checksum-failing
  registry values raise `ValueError`. No real pool/manager
  addresses are hardcoded (they are UNKNOWN here) — supply
  the registry from the chain source.

## Runner output (supplied record, exact as given)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Supplied runner record, from tools data for this folder:
state=passed, ranAt=2026-12-02 11:29 UTC,
run=https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46871661040

~~~text
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 41/41 checks passed
~~~

Exit code: the numeric exit code was not separately supplied in
the tools data (only state=passed), so no numeric exit is
invented here. This 41/41 record is for the prior committed
code and is not claimed as a pass for this commit's new
checksum/resolver code.

Local execution in this step: `python3 self_test.py; echo exit=$?`
is **UNRUN** (no execution available in this step), so no local
stdout/exit is claimed for this commit's files.

## Failing inputs from the supplied run

None. The supplied stdout above contains no `FAIL:` lines, so
there are no failing inputs to list verbatim from that run.
`self_test.py`/fixtures were not edited; only
`fetch_avalanche_hook_sources.py` changed (additive, above).

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN.
- New `keccak_256`/`checksum_address`/`resolve_pool_or_manager_address`
  code: UNRUN locally — EIP-55 vectors and fail-closed paths
  are untested in this step (existing self-test does not cover
  them, and it was not edited).
- Live Snowtrace pages / real pool & manager addresses: UNTESTED.
- Nothing uploaded or posted; no dataset URL exists.
