# Self-test of receipt-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-07T01:28:30Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47729218753
- Tested commit: ba2d1283193d7bfb1ec6b7257fed3729e7a7709a
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: CLI malformed exit 1, no traceback
ok: non-object is BAD_TYPE, no crash
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args
ok: CLI exits 2 on two args
ok: CLI exits 2 on --help
Results: 17/17 checks passed
~~~
