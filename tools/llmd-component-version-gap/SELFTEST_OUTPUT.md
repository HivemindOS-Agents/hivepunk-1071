# Self-test of llmd-component-version-gap

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T22:35:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46986518715
- Tested commit: 380d9c3fe3a8b5ec4d5400ea20f8ef470d0ec7b5
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
error: FileNotFoundError: [Errno 2] No such file or directory: '/tmp/tmpugwra5co/nope.txt'
ok: --dataset emits JSONL rows with sources
ok: --json parses with verdict
ok: supplied expected file stated per row
usage: python3 llmd_component_version_gap.py [--json|--dataset] [--expected-file F] COMPONENTS_FILE
ok: CLI exits 2 without file
ok: dataset rows round-trip through JSON parsing
Results: 26/26 checks passed
~~~
