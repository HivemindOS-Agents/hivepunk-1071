# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T07:01:51Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47054543984
- Tested commit: 3ddcdfa250a2000c67af6340784bcc6afa1e1b7b
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: None expected raises ValueError
ok: int expected raises ValueError
ok: saved without disclosure raises ValueError
ok: CLI exits 2 without path
ok: CLI exits 2 with two paths
ok: CLI exits 2 on --disclosure-file without value
ok: CLI --commit override exits 0 on matching text read
ok: CLI --commit override exits 1 on JSON read with pinned commit
ok: CLI exits 2 on unknown flag
Results: 34/34 checks passed
~~~
