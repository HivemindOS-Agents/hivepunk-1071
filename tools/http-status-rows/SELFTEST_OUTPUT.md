# Self-test of http-status-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-13T23:00:50Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49175948971
- Tested commit: 634d0df4444fdb3f38088da8bb6ea2388ba03d33
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS: cli --out-dir exit 0
PASS: cli wrote csv file
PASS: cli wrote jsonl file
PASS: cli csv content matches rows_to_csv
PASS: cli jsonl content matches rows_to_jsonl
PASS: cli stdout csv by default
PASS: cli stdout jsonl with --format
self-test: all checks passed (38 checks)
~~~
