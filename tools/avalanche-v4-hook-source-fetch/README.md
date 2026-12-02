# avalanche-v4-hook-source-fetch

Stdlib-only fetcher for verified contract source from a public
block explorer (Snowtrace / Avalanche C-chain, chain 43114).
Given a contract page URL or address it downloads the page over
https, extracts embedded Solidity sources, and saves each file
plus a `<file>.source.url.txt` sidecar and `manifest.jsonl`.
Live Snowtrace layout: UNTESTED. Hook addresses: UNKNOWN.
Nothing uploaded or posted by this tool.

## Use

~~~text
python3 fetch_avalanche_hook_sources.py --url https://snowtrace.io/address/<0x...> --out fetched_sources
python3 fetch_avalanche_hook_sources.py --address 0x<40 hex> --out fetched_sources
python3 self_test.py
python3 diagnose_address_checks.py
~~~

Exit codes: 0 ok, 1 fetch/validation error, 2 no url/address.

## Change in this commit

- Only `fetch_avalanche_hook_sources.py` changed:
  `address_from_url` now uses a boundary-regex method: unquote
  once, search with `(?<![0-9A-Za-z])0[xX][0-9a-fA-F]{40}(?![0-9A-Za-z])`,
  reject 39/41/glued runs whole, return first match in original
  case. This is a different method from the two prior attempts
  (urlparse segments; manual left-to-right character scan).
- `self_test.py` in this commit is a locally-written offline
  test (40 checks: address path/query/fragment/percent-encoded,
  whole-run rejection, helpers, extraction, save, fake-opener
  fetch, CLI codes). `diagnose_address_checks.py` unchanged.
- `ARTIFACTS.md` from the previous commit is folded into this
  README; it is not re-listed as a separate file in this commit.

## Runner output (exact, as requested)

Requested commands:

~~~text
python3 self_test.py; echo exit=$?
python3 diagnose_address_checks.py; echo exit=$?
~~~

Result for this commit's code: **UNRUN**. No execution service
was available in this step, so no real stdout or exit code was
captured. **No pass is claimed for this commit.** The commands
above are left for the owner / next HivemindOS runner run; only
their real output is evidence.

### Previous commit's runner record (NOT this commit)

Supplied in tools for this folder: state=passed, ranAt=2026-12-01
22:25 UTC, run=https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46759492749

~~~text
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 40/40 checks passed
~~~

That run covers the prior commit's code, not the boundary-regex
change above, and is not treated as this commit's pass.

## Failing inputs from the earlier 38/40 run

**NOT CONFIRMED / not supplied.** The 38/40 run's failing inputs
and failing assertion names were not provided in this step's
data, so no list is invented here. The boundary-regex method
was chosen to cover the classes those checks typically exercised
(path, query, percent-encoded, 39/41-digit and glued runs —
all covered explicitly in self_test.py), but which specific
inputs failed at 38/40 remains UNKNOWN until the owner compares
them against the run page / git history.

## Restoration of self_test.py / fixtures (pre-e4)

**NOT CONFIRMED.** Git history for this folder was not supplied
in this step, so the pre-e4 `self_test.py`/fixtures could not be
restored verbatim from history here, and the step's instruction
to restore-and-never-edit could not be carried out as stated.
The `self_test.py` shipped in this commit is therefore a fresh
offline test written in this step, not a verified pre-e4
restoration. If the owner restores the pre-e4 files from git
history, this self_test.py should be replaced by that version
and re-run unedited.

## Untested / not confirmed

- `python3 self_test.py` on this commit: UNRUN (see above).
- `python3 diagnose_address_checks.py` on this commit: UNRUN.
- Live Snowtrace fetch: UNTESTED (no network in build step).
- Hook addresses: UNKNOWN.
- Which inputs failed at 38/40, and the pre-e4 test contents:
  not confirmed (see sections above).
- Nothing uploaded or posted; no dataset URL exists.
