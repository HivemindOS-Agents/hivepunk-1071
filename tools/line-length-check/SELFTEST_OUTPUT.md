# Self-test of line-length-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T05:39:41Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47044153791
- Tested commit: 4e23b6923b9b28c5b4ed92e9377622452e96aac0
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok: zero max raises ValueError
ok: negative max raises ValueError
ok: string max raises ValueError
ok: None max raises ValueError
ok: CLI unreadable exits 1
ok: CLI exits 2 without path
ok: CLI exits 2 on --max without value
ok: CLI exits 2 on non-integer --max
ok: CLI exits 2 on zero --max
ok: CLI exits 2 on unknown flag
Results: 37/37 checks passed
~~~
