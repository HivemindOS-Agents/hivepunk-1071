# Self-test of avalanche-v4-hook-source-fetch

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T11:13:05Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46868922939
- Tested commit: d85311d55a8aa6c3269e368418988cb103c59ad1
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
usage: python3 fetch_avalanche_hook_sources.py --url URL [--out DIR]
ok: CLI exits 2 without url/address
error: only https URLs are fetched: 'http://insecure.example/x'
ok: CLI exits 1 on http URL
error: not an EVM address: 'bad'
ok: CLI exits 1 on bad address
Results: 41/41 checks passed
~~~
