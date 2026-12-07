# Self-test of artifacts-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-07T06:22:05Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47763132474
- Tested commit: 622ae2e6a6259b13f47c5abdf3c50c50b810d97a
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: CLI malformed exit 1, no traceback
ok: missing self-test is MISSING_SELFTEST
ok: CLI missing file exit 1, no traceback
ok: CLI exits 2 with no args (usage)
ok: CLI exits 2 on two paths (usage)
ok: CLI exits 2 on --help (usage)
Results: 19/19 checks passed
~~~
