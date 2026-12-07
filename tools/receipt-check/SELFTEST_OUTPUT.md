# Self-test of receipt-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-07T04:12:22Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47747539203
- Tested commit: ce94558b7504dd8460846065b0149922691507f2
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: CLI malformed exit 1, no traceback
ok: non-object is BAD_TYPE, no crash
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args
ok: CLI exits 2 on two paths
ok: CLI exits 2 on --help
Results: 31/31 checks passed
~~~
