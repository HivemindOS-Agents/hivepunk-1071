# Self-test of avalanche-v4-hook-source-fetch

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-11-30T10:30:38Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46400622023
- Tested commit: 6dbfc400d33b55a017616feac7def2534e58d723
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: address extracted from URL
FAIL: parsed address matches URL
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 38/40 checks passed
~~~
