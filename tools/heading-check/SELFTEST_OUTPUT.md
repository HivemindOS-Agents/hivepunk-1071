# Self-test of heading-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T04:34:11Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47036190554
- Tested commit: fa22efb69e10812192e26145a9e434f73ad6d0df
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: non-text input raises ValueError
ok: CLI clean exits 0
ok: CLI issues exits 1 with line numbers
ok: CLI --json parses, count 2
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable file exits 1, not clean
Results: 17/17 checks passed
~~~
