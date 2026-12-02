# Self-test of llmd-component-version-gap

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-02T22:03:16Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46980872291
- Tested commit: 75f375379e07973c3dad90c0bee8c4f4e79b9fc1
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmpwanlall2/nope.txt'
FAIL: --dataset emits JSONL rows with sources
ok: --json parses with verdict
ok: supplied expected file stated per row
usage: python3 llmd_component_version_gap.py [--json|--dataset] [--expected-file F] COMPONENTS_FILE
ok: CLI exits 2 without file
ok: dataset rows round-trip through JSON parsing
Results: 25/26 checks passed
~~~
