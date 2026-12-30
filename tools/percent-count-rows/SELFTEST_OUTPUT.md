# Self-test of percent-count-rows

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-30T18:41:51Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/52815478658
- Tested commit: 318398db9ef2a71392c4dffaded72aca961d8fc5
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
test_inline_string_samples (__main__.PercentCountRowsTest.test_inline_string_samples) ... FAIL
FAIL: test_inline_string_samples (__main__.PercentCountRowsTest.test_inline_string_samples)
Traceback (most recent call last):
AssertionError: Lists differ: [2, 1] != [2, 0]
Row 3: 0
Total: 3
Row 1: 1
Total: 1
Row 1: 1
Row 2: 2
Row 3: 0
Total: 3
~~~
