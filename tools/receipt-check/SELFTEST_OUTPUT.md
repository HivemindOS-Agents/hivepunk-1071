# Self-test of receipt-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-07T08:32:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47781268119
- Tested commit: cd6be994b597620a4acbcd685de10c8d8913d2be
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: non-object is BAD_TYPE, no crash
ok: CLI exits 2 with no args
ok: CLI exits 2 on two paths
ok: CLI exits 2 on --help
ok: CLI exits 2 on --summary alone
ok: CLI exits 2 on duplicate --summary
Results: 21/21 checks passed
~~~
