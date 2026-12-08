# provenance-row

Small stdlib-only checker for one provenance markdown row.

## What it does

`provenance_row.py` parses a single markdown table row with labelled
cells (for example `| Repo | example-repo | Issue | example-repo/issues#58 |`),
finds the `Issue` cell, and verifies it matches an expected
`<owner>/<repo>/issues#<number>` value. On a match it prints
`ok: Issue cell is example-repo/issues#58` (with the actual value).
It never touches the network or any file outside arguments it is given.

## How to run

```
python3 self_test.py
```

The self-test imports only `provenance_row`, builds its sample row in
memory, and exits 0 only when every check passes. It writes nothing.

## Untested / not confirmed

This step ran no command, so the self-test is UNRUN from here and no
pass is claimed. The gate statement supplied for this step says the
pre-existing provenance-row folder read clean at 2026-11-13 05:28 UTC
and should be kept as it is; the contents of that folder, its
SELFTEST_OUTPUT.md, and the sha256 of tools/issue-watch/self_test.py
were not shown in this step, so they are not confirmed here. The owner
must verify those pins in the repository before committing this folder,
and must not commit these files if they would replace a pinned file.
