# Self-test of file-hash-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-03T09:29:10Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47076428046
- Tested commit: fa2e9694c8aa9a3f04aee32c2051590353281e3b
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: valid entries ok, duplicate path flagged (colon form also parsed)
ok: parse_manifest_text(123) raises ValueError
ok: check_manifest('') raises ValueError
ok: CLI exits 2 with two manifests
ok: CLI exits 2 on unknown flag
ok: CLI exits 2 when the manifest itself is missing
ok: relative paths resolve relative to the manifest directory
ok: base_dir override is honoured
ok: hash_file matches hashlib for binary content
Results: 23/24 checks passed
~~~
