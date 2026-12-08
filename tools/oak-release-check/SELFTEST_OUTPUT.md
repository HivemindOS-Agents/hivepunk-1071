# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T02:39:49Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47972593247
- Tested commit: 53467a7b6aa8a6002cf3cb6a3e8660ff4084f2ca
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args (usage)
ok: CLI exits 2 on two paths (usage)
ok: CLI exits 2 on --help (usage)
ok: CLI exits 2 on --summary alone (usage)
ok: CLI exits 2 on duplicate --summary (usage)
Results: 46/46 checks passed
~~~
