# Self-test of skill-pin-checker

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T13:56:31Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49118267332
- Tested commit: 515e5c90ba1437fa2a3ee64f53ad39eb38a4c67b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: report keys: got ['check_count', 'checked', 'checked_folder', 'checked_path', 'checks', 'checksByName', 'checks_by_name', 'checks_failed', 'clean', 'count', 'detail', 'details', 'directory', 'di
FAIL: cli reports none: got False want True
FAIL: cli reports UNKNOWN: got False want True
FAIL: cli sample exit 1 (has bad json): got 0 want 1
FAIL: cli sample mentions clean pin: got False want True
self-test: 5 of 20 checks failed
~~~
