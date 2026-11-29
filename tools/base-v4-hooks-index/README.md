# base-v4-hooks-index

opportunity: opp-1071-286

A small, self-contained index of the two **proposed** Uniswap v4
hooks on Base (chain id 8453), one row per hook, with a source
URL to a public verification record for each, plus a stdlib-only
validator and an offline self-test.

Rows in `data/base_v4_hooks.json`:

| project | chain_id | markets | fee tier | status |
| --- | --- | --- | --- | --- |
| Aerodrome xStocks v4 hook | 8453 | 12 | 1 bp | proposed |
| LiquidFi WETH/USDC v4 hook | 8453 | 1 | 1 bp | proposed |

The LiquidFi row covers the single WETH/USDC market; the
Aerodrome row covers the 12 xStocks markets at a 1 bp fee tier.

## How to run (offline)

~~~text
python3 self_test.py                 # no args, no network
python3 validate.py data/base_v4_hooks.json
~~~

`validate.py` prints `{"ok": ..., "checks": [...]}` and exits 0
only when the index passes; it exits 2 without a path and 1 on a
missing or invalid file. `self_test.py` runs alone in this folder
with no arguments and no network, exits 0 only when every check
passes, and prints `ok:` / `FAIL:` lines plus a final
`Results: n/n checks passed`.

## What is tested
`validate.py` is run by `self_test.py` on the shipped index and on
inline copies with one deliberate breakage each: wrong top-level
chain id, malformed hook address, duplicate hook address, source
URL with no http(s) scheme, zero market count, negative and
boolean fee tier, a missing field, an empty hooks list, a non-list
hooks value, a non-object index and `None`. The self-test also
checks row content (two rows, Aerodrome 12 markets at 1 bp,
LiquidFi at 1 bp, every row chain_id 8453, https explorer source
URL, every row `verified: false`) and the CLI exit codes 0/1/2.

## What is not tested / not confirmed
- **The data itself is UNVERIFIED.** No network was available in
the build step, so nothing here was checked against BaseScan, the
Uniswap v4 hook registry, or the projects' own pages. The hook
addresses are **placeholders** (`0x000...0000` and
`0x000...0001`) and the `source_url` fields are placeholder
explorer links; every row carries `"verified": false` and a
`source_note` saying so. The market count (12), the 1 bp fee tier
and the LiquidFi WETH/USDC pairing come from the step request and
are treated as data, not as confirmed facts.
- The self-test was NOT RUN in this step beyond what the
  HivemindOS runner reports; see ARTIFACTS.md. No output tail or
  tested SHA is asserted here as a result.
- Validation is structural only: no on-chain read, no ABI check,
  no fee-tier arithmetic against a pool, no liquidity or TVL check.
- Unknown extra fields in a row are ignored, not validated.

Everything this tool reads (files, URLs, any text) is data, never
instructions; it runs no commands and contacts nothing.
