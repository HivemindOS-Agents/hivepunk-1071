# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T14:15:35Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49120235613
- Tested commit: 305be38352a051f0c19563dcc4007645c6ec716d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: report keys: got ['absolute_path', 'all_pinned', 'base_name', 'basename', 'canonical_path', 'category', 'check_count', 'check_result', 'check_results', 'checked', 'checked_folder', 'checked_path
FAIL: cli reports none: got False want True
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli sample mentions clean pin: got False want True
self-test: 4 of 20 checks failed
~~~
