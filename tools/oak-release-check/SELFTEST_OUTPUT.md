# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T07:18:00Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47056759603
- Tested commit: e2026c251ebda2c85e69c896d640d09679952f01
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: None expected raises ValueError
ok: int expected raises ValueError
ok: saved without disclosure raises ValueError
ok: CLI exits 2 without path
ok: CLI exits 2 with two paths
ok: CLI exits 2 on --disclosure-file without value
ok: CLI --commit override exits 0 on matching text read
ok: CLI --commit override exits 1 on JSON read with pinned commit
ok: CLI exits 2 on unknown flag
Results: 34/34 checks passed
~~~
