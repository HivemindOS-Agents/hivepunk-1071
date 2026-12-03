# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T02:40:57Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47021592580
- Tested commit: c95e9218a6b117d3842f9202dd94f52c0fd80964
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: format: verdict in output
ok: CLI match exits 0 with disclosure
ok: CLI mismatch exits 1
ok: CLI --json parses, disclosure exact
ok: CLI exits 2 without path
ok: CLI exits 2 on unknown flag
Results: 25/25 checks passed
~~~
