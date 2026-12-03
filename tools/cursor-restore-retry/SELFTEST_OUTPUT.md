# Self-test of cursor-restore-retry

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T17:57:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47168134552
- Tested commit: 385d4cefbcebe84c87d12ea1df26ccf75a82a13d
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: CLI text completed
ok: CLI exits 1 on unreadable file
ok: CLI exits 1 on non-UTF8 file
ok: CLI exits 2 with no arguments
ok: CLI exits 2 on duplicated --json
ok: CLI exits 2 on unknown flag
Results: 20/20 checks passed
~~~
