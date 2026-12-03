# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T10:51:20Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47090124559
- Tested commit: 7455b1ed7f545206569195f0f5b873b3ab728e09
- Verified by: runner
- Check from: base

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
