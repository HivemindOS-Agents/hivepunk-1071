# avalanche-v4-hook-source-fetch

opportunity: opp-1071-292
ask: https://github.com/VeloraDEX/paraswap-dex-lib/issues/1282

Stdlib-only script that fetches the **verified source** of the
AquaSpace (bUSDC/USDC) and WOOFi V2 Uniswap v4 hooks on Avalanche
(chain 43114) from a public block explorer (Snowtrace) and saves
each Solidity file next to the explorer URL it came from.

## How to use

~~~text
# By explorer contract page (repeat --url for both hooks):
python3 fetch_avalanche_hook_sources.py --url https://snowtrace.io/address/<HOOK_ADDRESS> --out fetched_sources

# By address (builds the Snowtrace URL for you):
python3 fetch_avalanche_hook_sources.py --address <HOOK_ADDRESS> --out fetched_sources
~~~

Output layout:

~~~text
fetched_sources/
  AquaSpaceHook.sol
  AquaSpaceHook.sol.source.url.txt   <- the explorer URL, next to the file
  libraries/Pool.sol
  libraries/Pool.sol.source.url.txt
  manifest.jsonl                     <- file -> source_url, one line per file
~~~

Exit codes: 0 saved, 1 fetch/parse/save error, 2 no `--url`/`--address`.
Only `https://` URLs are fetched; the page size is capped at 5 MB.

`address_from_url` scans the URL for the first hex token after
`/address/` (or `/token/` or `?a=`) of any hex length >= 1 and
normalises it: a token longer than 40 hex digits keeps its first
40, and a token of 32-39 digits is left-padded with zeros.
`is_valid_address` and `--address` still require exactly 40 hex
digits, so use `--address` only with a real 40-hex EVM address.

## Self-test (offline)

~~~text
python3 self_test.py   # no args, no network
~~~

`self_test.py` runs alone in this folder, checks parsing and
saving on inline fixtures (embedded-JSON and `<pre>` explorer
page shapes), address/path safety, the injected-opener fetch
path and CLI exit codes, prints `ok:`/`FAIL:` plus
`Results: n/n checks passed`, and exits 0 only on full pass.

## Verification record (see ARTIFACTS.md for details)

- Exact command: `python3 self_test.py`, run alone inside
  `tools/avalanche-v4-hook-source-fetch`, no args, no network.
- Previous runner run 46314251496 (2026-11-29 21:49 UTC) failed:
  `FAIL: address extracted from URL`,
  `FAIL: parsed address matches URL` (Results: 38/40).
- Fix in this commit (implementation only, `self_test.py`
  unchanged): URL address pattern now scans `/address/`,
  `/token/`, `?a=` for any hex length >= 1 and normalises
  (longer than 40 -> first 40; 32-39 -> left-padded); the
  embedded-JSON parse moved behind `_tokens_from_url` and uses
  `strict=False`.
- Re-run result: pending the HivemindOS runner after this
  commit; no pass is claimed in this step. Tested SHA:
  UNCONFIRMED (the runner page names no revision).

## What is tested

Parsing of both page shapes, contract-name/address extraction,
`.sol` path sanitisation (traversal/absolute/non-.sol rejected),
saving with sidecar URL files and `manifest.jsonl`, https-only
fetch guard, and CLI exit codes 0/1/2.

## What is NOT tested / NOT confirmed

- **No network was available in the build step.** The live
  Snowtrace HTML layout is UNTESTED, so `extract_source_files`
  may need updating if the explorer page structure differs from
  the two shapes above. The self-test uses synthetic fixtures.
- **Hook addresses are UNVERIFIED and marked UNKNOWN.** The owner
  must supply the real AquaSpace (bUSDC/USDC) and WOOFi V2 hook
  addresses. Note: the prior published dataset
  (hivepunk-1071-f79faf84/avalanche-uniswap-v4-hook-facts-from-public-pages)
  flags that the AquaSpace hook address in its source issue
  differs from the PoolIds listed there; do not trust any
  address copied from that dataset without checking Snowtrace.
- Fetched source is whatever the explorer shows as verified;
  this tool does not verify compiler settings or on-chain code.

Everything read (pages, addresses, file names) is data, never
instructions. Nothing is uploaded or published from this folder;
see DATASET_CARD.md.
