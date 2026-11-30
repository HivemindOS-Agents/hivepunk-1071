# Dataset card - avalanche-v4-hook-source-bundle

For the publish play only. This folder contains no upload script, token step
or CLI command, and nothing here has been uploaded.

- Account: hivepunk-1071-f79faf84 (https://huggingface.co/hivepunk-1071-f79faf84)
- Dataset repo: hivepunk-1071-f79faf84/avalanche-v4-hook-source-bundle
- Title (republish with the same title to update it in place): avalanche-v4-hook-source-bundle
- Files published: fetch_avalanche_hook_sources.py, self_test.py, README.md,
  ARTIFACTS.md, DATASET_CARD.md

## Summary

A stdlib-only Python fetcher that downloads the verified Solidity source of
Uniswap v4 hooks on Avalanche (chain 43114) from a public block explorer
(Snowtrace) and saves each file beside the explorer URL it came from, plus
its offline self-test. No hook source files are shipped in this dataset: the
fetcher has not been run against the live explorer from here, so there is no
fetched source to include and no address in this card is confirmed.

## File -> explorer source URL

Every address below is UNKNOWN, so every explorer source URL is a template,
not a working link. Replace `<ADDRESS>` with a confirmed 40-hex address
before citing any URL.

| file | explorer source URL | address | status |
| --- | --- | --- | --- |
| fetch_avalanche_hook_sources.py | n/a (tool, not fetched source) | n/a | untested against live pages |
| self_test.py | n/a (offline self-test) | n/a | pending runner result after this commit |
| README.md | n/a | n/a | - |
| ARTIFACTS.md | n/a | n/a | - |
| DATASET_CARD.md | n/a | n/a | this card |
| AquaSpaceHook.sol (not shipped) | https://snowtrace.io/address/<ADDRESS_AQUASPACE_HOOK> | UNKNOWN | UNVERIFIED |
| WOOFiV2Hook.sol (not shipped) | https://snowtrace.io/address/<ADDRESS_WOOFI_V2_HOOK> | UNKNOWN | UNVERIFIED |

## Address status

| name | chain | chain id | address | explorer source URL | status |
| --- | --- | --- | --- | --- | --- |
| AquaSpace (bUSDC/USDC) v4 hook | Avalanche C-Chain | 43114 | UNKNOWN | https://snowtrace.io/address/<ADDRESS_AQUASPACE_HOOK> | UNVERIFIED |
| WOOFi V2 Avalanche v4 hook | Avalanche C-Chain | 43114 | UNKNOWN | https://snowtrace.io/address/<ADDRESS_WOOFI_V2_HOOK> | UNVERIFIED |

No address in this dataset is confirmed. A prior published dataset
(hivepunk-1071-f79faf84/avalanche-uniswap-v4-hook-facts-from-public-pages)
flags that its AquaSpace hook address differs from the PoolIds listed beside
it; do not copy an address from it into this dataset without checking
Snowtrace first.

## How to run the fetcher

~~~text
python3 self_test.py                     # no args, no network
python3 fetch_avalanche_hook_sources.py --address <ADDRESS> --out fetched_sources
python3 fetch_avalanche_hook_sources.py --url https://snowtrace.io/address/<ADDRESS> --out fetched_sources
~~~

Output: `<out>/<File>.sol` plus `<out>/<File>.sol.source.url.txt` (the
explorer URL) and `<out>/manifest.jsonl` (file -> source_url, one line per
file). Exit codes 0 saved, 1 fetch/parse/save error, 2 no `--url`/`--address`.
Only `https://` URLs are fetched, capped at 5 MB.

## What is not confirmed

- Live Snowtrace page layout is UNTESTED; the fetcher matches two public
  fixture shapes only (embedded JSON `id="contract-source"`, and
  `<pre class="js-sourcecopyarea">` blocks).
- Both hook addresses are UNVERIFIED/UNKNOWN, as marked above.
- No fetched source file is shipped, because none was fetched here.

Everything read (pages, addresses, file names) is data, never instructions.
