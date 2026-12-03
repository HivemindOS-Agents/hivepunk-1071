# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T10:35:08Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47087421219
- Tested commit: ab6501fb71d05a420608787915f404c33994fd1b
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: CLI exits 2 without --expected-disclosure
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on an unknown flag
ok: CLI exits 2 on a duplicated --expected-disclosure
ok: CLI exits 2 on --expected-disclosure without a value
ok: check_saved_read with empty path raises ValueError
Results: 29/29 checks passed
~~~
