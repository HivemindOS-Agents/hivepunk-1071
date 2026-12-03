# Self-test of receipt-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T03:45:47Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47030081605
- Tested commit: f98eaae2860ae91901d4f678f1bc93a1effa452c
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: CLI valid exits 0
ok: CLI invalid exits 1
ok: CLI --json parses
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable exits 1, not valid
Results: 37/37 checks passed
~~~
