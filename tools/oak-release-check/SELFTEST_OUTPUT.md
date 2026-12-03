# Self-test of oak-release-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T00:45:46Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47005862497
- Tested commit: 4d79c018aa24bd872c0ab5a14ffd01c441ba1275
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: examples/saved_read.txt present in tool folder
ok: examples/saved_read.txt -> MATCH
ok: examples/saved_read.txt all sub-checks ok
ok: CLI on examples/saved_read.txt exits 0
ok: CLI on examples/saved_read.txt prints verdict: MATCH
ok: CLI on examples/saved_read.txt prints disclosure and saved version
Results: 27/27 checks passed
~~~
