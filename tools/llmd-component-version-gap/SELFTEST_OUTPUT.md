# Self-test of llmd-component-version-gap

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T11:46:46Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46874461473
- Tested commit: 2b408142581b78806d138ee4abea495ab9270e1d
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: two mismatches vs v1.0.0
ok: aligned pin is not a mismatch
ok: non-version tag ignored
ok: empty text -> no pins
ok: expected version normalized
mismatches: 2
Results: 15/15 checks passed
~~~
