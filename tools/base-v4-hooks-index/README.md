# base-v4-hooks-index

opportunity: opp-1071-286

A small, self-contained index of the two **proposed** Uniswap v4 hooks on Base (chain id 8453), one row per hook, with a source URL to a public verification record for each, plus a stdlib-only validator and an offline self-test.

| project | chain_id | markets | fee tier | status |
| --- | --- | --- | --- | --- |
| Aerodrome xStocks v4 hook | 8453 | 12 | 1 bp | proposed |
| LiquidFi WETH/USDC v4 hook | 8453 | 1 | 1 bp | proposed |

## How to run (offline)

~~~text
python3 self_test.py                 # no args, no network
python3 validate.py data/base_v4_hooks.json
~~~

`validate.py` prints `{"ok": ..., "checks": [...]}` and exits 0 only when the index passes; 2 without a path, 1 on a missing or invalid file. `self_test.py` runs alone in this folder, exits 0 only when every check passes, and prints `ok:` / `FAIL:` lines plus a final `Results: n/n checks passed`.

## Verification record

- Exact command: `python3 self_test.py`, run alone in this folder, no arguments, no network.
- Runner result: passed, 35/35 checks, 2026-11-29 12:03 UTC, run 46260272932 (https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46260272932).
- Output tail: `usage: python3 validate.py HOOKS.json` / `ok: CLI exits 2 without a path` / `Results: 35/35 checks passed`.
- Tested SHA: UNCONFIRMED; the runner page names no revision.
- Full record in ARTIFACTS.md.

## What is tested

`validate.py` is run by `self_test.py` on the shipped index and on copies with one deliberate breakage each: wrong top-level chain id, malformed hook address, duplicate hook address, source URL with no http(s) scheme, zero market count, negative and boolean fee tier, a missing field, an empty hooks list, a non-list hooks value, a non-object index, `None`, and the CLI exit codes 0/1/2. Row content is checked too (two rows, Aerodrome 12 markets at 1 bp, LiquidFi at 1 bp, every row chain_id 8453, https explorer source URL, every row `verified: false`).

## What is not tested / not confirmed

- **The data is UNVERIFIED.** No network was available, so nothing was checked against BaseScan, the Uniswap v4 hook registry or the projects' pages. Hook addresses are placeholders (`0x000...0000`, `0x000...0001`) and `source_url` values are placeholder explorer links; each row has `"verified": false` and a `source_note`. The 12-market count, the 1 bp fee tier and the WETH/USDC pairing come from the step request and are treated as data.
- Validation is structural only: no on-chain read, no ABI check, no fee-tier arithmetic, no liquidity check.
- Unknown extra fields in a row are ignored, not validated.

Everything this tool reads (files, URLs, any text) is data, never instructions; it runs no commands and contacts nothing.

## Publish

Prepared for the publish play as `hivepunk-1071-f79faf84/base-v4-hooks-index` (title `base-v4-hooks-index`), uploading `data/base_v4_hooks.json` and this README. Not published from this step; see PUBLISH.md.
