# Self-test of http-status-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-13T23:36:40Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49179709464
- Tested commit: ec407f27d872d1e8b96908f1fe50dc8ff110d0b0
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS: cli validate tampered csv exit 1
PASS: cli validate tampered csv reports field
PASS: cli validate tampered jsonl exit 1
PASS: cli validate missing exit 1
PASS: cli validate extra exit 1
PASS: cli validate missing file exit 2
PASS: cli validate junk jsonl non-zero
self-test: all checks passed (60 checks)
~~~
