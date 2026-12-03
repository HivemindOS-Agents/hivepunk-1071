# Self-test of file-hash-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-03T09:45:41Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47079141497
- Tested commit: 370b04574f8fd11b1e7fef180bcfcbce1a426875
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
ok: parse_manifest_text(123) raises ValueError
ok: check_manifest('') raises ValueError
ok: CLI exits 2 with two manifests
ok: CLI exits 2 on unknown flag
ok: CLI exits 2 when the manifest itself is missing
ok: relative paths resolve relative to the manifest directory
ok: base_dir override is honoured
ok: hash_file matches hashlib for binary content
Results: 25/25 checks passed
~~~
