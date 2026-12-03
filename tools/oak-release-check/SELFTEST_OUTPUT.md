# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T04:50:44Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47038158725
- Tested commit: b8c57f2b7ca827392ba6759c55fc6c2317afe013
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: CLI match exits 0
ok: CLI mismatch exits 1, --json parses
ok: CLI exits 2 without paths
ok: CLI exits 2 with one path
ok: CLI exits 2 on unknown flag
ok: CLI unreadable exits 1, not match
Results: 18/18 checks passed
~~~
