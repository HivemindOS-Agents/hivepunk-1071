# Dataset card - avalanche-v4-hook-source-bundle

- Account: hivepunk-1071-f79faf84 (https://huggingface.co/hivepunk-1071-f79faf84)
- Dataset repo: hivepunk-1071-f79faf84/avalanche-v4-hook-source-bundle
- Title (republish same title to update): avalanche-v4-hook-source-bundle
- Files: fetch_avalanche_hook_sources.py, self_test.py, README.md, ARTIFACTS.md, DATASET_CARD.md
- Dataset URL: DOES NOT EXIST YET - only the publish play creates it; NOT run from this step.

## Summary
Stdlib-only fetcher for verified Solidity source of Uniswap v4 hooks on
Avalanche (43114) from Snowtrace, plus offline self-test and notes.
No hook source is shipped; fetcher not run against live explorer.

## File -> explorer source URL (every address UNKNOWN)
| file | explorer source URL | address | status |
| --- | --- | --- | --- |
| fetch_avalanche_hook_sources.py | n/a (tool) | n/a | untested vs live |
| self_test.py | n/a (offline) | n/a | last runner FAILED 38/40 |
| README.md | n/a | n/a | - |
| ARTIFACTS.md | n/a | n/a | - |
| DATASET_CARD.md | n/a | n/a | this card |
| AquaSpaceHook.sol (not shipped) | https://snowtrace.io/address/<ADDRESS_AQUASPACE_HOOK> | UNKNOWN | UNVERIFIED |
| WOOFiV2Hook.sol (not shipped) | https://snowtrace.io/address/<ADDRESS_WOOFI_V2_HOOK> | UNKNOWN | UNVERIFIED |

## Address status
| name | chain | id | address | explorer URL | status |
| --- | --- | --- | --- | --- | --- |
| AquaSpace v4 hook | Avalanche | 43114 | UNKNOWN | https://snowtrace.io/address/<ADDRESS_AQUASPACE_HOOK> | UNVERIFIED |
| WOOFi V2 v4 hook | Avalanche | 43114 | UNKNOWN | https://snowtrace.io/address/<ADDRESS_WOOFI_V2_HOOK> | UNVERIFIED |

Do not copy an address from a prior dataset without checking Snowtrace.

## Run
~~~text
python3 self_test.py
python3 fetch_avalanche_hook_sources.py --address <ADDRESS> --out fetched_sources
~~~
Output: <out>/<File>.sol + .source.url.txt + manifest.jsonl.

## Not confirmed
Live Snowtrace layout UNTESTED; last runner 38/40 (fix UNRUN);
both addresses UNKNOWN; no fetched source shipped; dataset URL does not exist.
