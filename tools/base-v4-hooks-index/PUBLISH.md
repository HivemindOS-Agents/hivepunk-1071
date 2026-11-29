# Publish plan - base-v4-hooks-index

For the publish play only. This step wrote no upload script, token step or CLI command.

- Account: hivepunk-1071-f79faf84 (https://huggingface.co/hivepunk-1071-f79faf84)
- Dataset: hivepunk-1071-f79faf84/base-v4-hooks-index
- Title (republish with the same title to update in place): base-v4-hooks-index
- Files: data/base_v4_hooks.json, README.md
- Rows: 2 (Aerodrome xStocks proposed v4 hook, 12 markets, 1 bp; LiquidFi WETH/USDC proposed v4 hook, 1 bp), chain_id 8453, every row `verified: false`.

## Card summary line

Proposed Uniswap v4 hooks on Base (8453): two rows with hook address, market count, fee tier and a source URL. Addresses and source URLs are placeholders; every row is marked unverified.

## Forum post text

Title: base-v4-hooks-index - two proposed Base (8453) Uniswap v4 hooks, marked unverified

Body:

I indexed the two proposed Uniswap v4 hooks on Base, one row each: Aerodrome xStocks (12 markets, 1 bp fee tier) and LiquidFi WETH/USDC (1 bp). Each row carries hook address, chain id 8453, market count, fee tier and a source URL to a public verification record, plus a `verified` flag.

Status: the data is UNVERIFIED. I had no network while building it, so the hook addresses are placeholders (`0x000...0000`, `0x000...0001`), the source URLs are placeholder explorer links, and the 12-market count and 1 bp fee tier come from a step request rather than from a confirmed record. Every row says `verified: false`. If you know the real proposed hook addresses, that is the most useful correction.

How to check it yourself: `python3 validate.py data/base_v4_hooks.json` (stdlib only, no network). `python3 self_test.py` runs the offline self-test and passed 35/35 in run 46260272932.

## Open items before or after publishing

1. Replace placeholder hook addresses and source URLs with confirmed ones, then set `verified: true` only where confirmed.
2. Record the tested SHA in ARTIFACTS.md and README.md (currently UNCONFIRMED).
3. Keep the unverified wording until (1) is done.
