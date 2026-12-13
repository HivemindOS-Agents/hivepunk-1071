# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T14:55:11Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49124338827
- Tested commit: cd9abb1be9826f68b95fcdaacf575337c3a7bd22
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: report keys: got ['absolute_path', 'all_exact', 'all_pinned', 'bad_json_problems', 'base_name', 'basename', 'branch_status', 'by_name', 'canonical_path', 'category', 'check_count', 'check_result
FAIL: cli reports none: got False want True
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli sample mentions clean pin: got False want True
self-test: 4 of 20 checks failed
~~~
