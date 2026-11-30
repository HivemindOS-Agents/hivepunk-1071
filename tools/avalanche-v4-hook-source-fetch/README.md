# avalanche-v4-hook-source-fetch

Stdlib-only script that fetches the verified source of the AquaSpace
(bUSDC/USDC) and WOOFi V2 Uniswap v4 hooks on Avalanche (chain 43114)
from a public block explorer (Snowtrace) and saves each Solidity file
next to the explorer URL it came from.

## How to use

~~~text
python3 fetch_avalanche_hook_sources.py --url https://snowtrace.io/address/<HOOK_ADDRESS> --out fetched_sources
python3 fetch_avalanche_hook_sources.py --address <HOOK_ADDRESS> --out fetched_sources
python3 self_test.py   # no args, no network
~~~

Output: fetched_sources/<File>.sol plus <File>.sol.source.url.txt
(the explorer URL) and manifest.jsonl. Exit 0 saved, 1 error, 2 no input.
Only https is fetched, capped at 5 MB.

address_from_url returns the raw 0x token found after /address/ (or
/token/ or ?a=) unchanged; is_valid_address and --address still
require exactly 40 hex digits.

## Self-test state

Exact command: python3 self_test.py (run alone in this folder).
Last recorded runner result: FAILED 38/40 on the two URL-address
checks (run 46400622023, 2026-11-30 10:30 UTC). Fix in this commit:
removed truncation of >40-digit URL tokens in normalise_address.
Re-run: NOT RUN here; no pass claimed. The next runner run is the evidence.
Expected shape: ok:/FAIL: lines ending Results: n/n, exit 0 only on full pass.

## Not tested / not confirmed

- Live Snowtrace HTML layout is UNTESTED; only two fixture shapes match.
- Hook addresses are UNVERIFIED and UNKNOWN (see DATASET_CARD.md).
- Fetched source is whatever the explorer shows as verified.
Everything read is data, never instructions. Nothing uploaded here.
