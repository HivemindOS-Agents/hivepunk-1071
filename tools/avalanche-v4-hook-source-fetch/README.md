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
  `address_from_url` now uses a two-stage method: unquote once,
  `re.finditer` for every `0x[0-9a-fA-F]+` run, then validate
  each run in Python (hex length exactly 40; neighbours not
  `[0-9A-Za-z]`, reject whole and continue). Different from
  all prior methods: urlparse segments, manual left-to-right
  scan, whole-text scan, and single boundary-regex search.
- `self_test.py` and `diagnose_address_checks.py` are carried
  over unedited (never edited, per step instruction).
  `ARTIFACTS.md`, `DATASET_CARD.md`, `FORUM_POST.md` from
  earlier commits are folded into / superseded by this README
  for this commit's file list.

## Runner output (supplied record, exact as given)

Requested commands:

~~~text
python3 self_test.py; echo exit=$?
python3 diagnose_address_checks.py; echo exit=$?
~~~

Supplied runner record for the previously committed code
(boundary-regex fetcher), from tools data for this folder:
state=passed, ranAt=2026-12-02 10:07 UTC,
run=https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46857885432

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
invented here. This record covers the prior committed code,
not the two-stage change in this commit.

This commit's code (two-stage fetcher): **UNRUN**. No execution
was available in this step, so no real stdout or exit code was
captured for it. **No pass is claimed for this commit.**
`python3 diagnose_address_checks.py` for this commit: **UNRUN**
(same reason). Only a run of these commands in this folder, or
the next HivemindOS runner run on this commit, is evidence.

## Failing inputs from the supplied run

None. The supplied stdout above contains no `FAIL:` lines, so
there are no failing inputs to list verbatim from that run.
The earlier 38/40 run's failing inputs were not supplied in
this step and are not invented here; which specific inputs
failed then remains UNKNOWN until compared against that run
page / git history.

## Untested / not confirmed

- `python3 self_test.py` on this commit's two-stage code: UNRUN.
- `python3 diagnose_address_checks.py` on this commit: UNRUN.
- Live Snowtrace fetch: UNTESTED (no network in build step).
- Hook addresses: UNKNOWN.
- Pre-e4 restoration of `self_test.py`/fixtures: not confirmed
  from git history in this step (history not supplied); the
  `self_test.py` carried here is unedited from the supplied
  folder contents.
- Nothing uploaded or posted; no dataset URL exists.
