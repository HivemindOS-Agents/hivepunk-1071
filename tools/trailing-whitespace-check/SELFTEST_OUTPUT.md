# Self-test of trailing-whitespace-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T05:23:29Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47042175908
- Tested commit: dfd475990649c25f3625f9adc9e2598b29b643b1
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: non-text input raises ValueError
ok: CLI clean exits 0
ok: CLI findings exit 1 with file:line
ok: CLI --json parses, aggregates
ok: CLI unreadable exits 1
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
Results: 26/26 checks passed
~~~
