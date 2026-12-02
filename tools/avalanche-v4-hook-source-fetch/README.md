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

- No functional change this commit. The supplied runner record
  below shows 41/41 checks passed on the existing two-stage
  fetcher, so no failing checks needed a fix and no blind
  rewrite was made. `self_test.py` and `diagnose_address_checks.py`
  are carried over unedited (never edited, per step instruction).
- `address_from_url` (existing code): unquote once, `re.finditer`
  for every `0x[0-9a-fA-F]+` run, then validate each run in
  Python (hex length exactly 40; neighbours not `[0-9A-Za-z]`,
  reject whole and continue). Different from all prior methods:
  urlparse segments, manual left-to-right scan, whole-text scan,
  and single boundary-regex search.
- `ARTIFACTS.md`, `DATASET_CARD.md`, `FORUM_POST.md` from
  earlier commits are folded into / superseded by this README
  for this commit's file list.

## Runner output (supplied record, exact as given)

Requested command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Supplied runner record, from tools data for this folder:
state=passed, ranAt=2026-12-02 11:13 UTC,
run=https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46868922939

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
invented here. This is the exact stdout tail supplied; the full
stdout was not supplied in this step.

Previous supplied records, same code: state=passed,
ranAt=2026-12-02 10:56 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46866224538
(41/41, no FAIL lines); ranAt=2026-12-02 10:40 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46863443496
(41/41, no FAIL lines); ranAt=2026-12-02 10:23 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46860679977
(41/41, no FAIL lines); ranAt=2026-12-02 10:07 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46857885432
(41/41, no FAIL lines).

Local execution in this step: `python3 self_test.py; echo exit=$?`
is **UNRUN** (no execution available in this step), so no local
stdout/exit is claimed. `python3 diagnose_address_checks.py`: **UNRUN**.
Only the supplied runner records above, and any future run of these
commands in this folder, is evidence.

## Failing inputs from the supplied run

None. The supplied stdout above contains no `FAIL:` lines, so
there are no failing inputs to list verbatim from that run and
no fetcher change was made to fix them. The earlier 38/40 run's
failing inputs were not supplied in this step and are not
invented here. Since there were no failures, per instruction
the fetcher was not changed.

## Untested / not confirmed

- Local `python3 self_test.py` in this step: UNRUN.
- `python3 diagnose_address_checks.py` in this step: UNRUN.
- Live Snowtrace fetch: UNTESTED (no network in build step).
- Hook addresses: UNKNOWN.
- Pre-e4 restoration of `self_test.py`/fixtures: not confirmed
  from git history in this step (history not supplied); the
  `self_test.py` carried here is unedited from the supplied
  folder contents.
- Nothing uploaded or posted; no dataset URL exists.
