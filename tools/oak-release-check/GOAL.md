# GOAL - oak-release-check

Checkable goal: an offline checker in
tools/oak-release-check/ that verifies a saved
read of @oakagentkit/addon against pinned
OakAgentKit/oak commit
edd889b3fdd0a0964533086d21d3e66d6801219b
(repo, commit, commit URL, package, and exact
disclosure text when supplied), with a small
saved-read example fixture, --json mode, and
exits 0 clean / 1 findings / 2 usage.

Tasks:
1. Checker oak_release_check.py - done.
2. self_test.py with the saved_read_example
   fixture (temp-dir only) - done.
3. README.md reconciled with the current
   checker saved-read schema and CLI
   (file first, then --json) - done.
4. ARTIFACTS.md recording runs - updated in
   this step: supplied runner pass recorded
   (27/27, 2026-12-03 14:08 UTC, run
   47123197879, tail output preserved), and
   the deterministic stdout/exit (0) for
   `python3 oak_release_check.py saved_read_example.json --json`
   on the in-folder fixture is set out. This step
   ran nothing and claims no pass for itself;
   that stdout is not yet confirmed by an
   owner direct run.
5. Owner/runner direct runs of
   `python3 self_test.py; echo exit=$?` and
   `python3 oak_release_check.py saved_read_example.json --json`,
   with exact full stdout/exit pasted into
   ARTIFACTS.md - pending. The self-test
   already covers CLI --json on the in-folder
   fixture, but the direct command record
   remains outstanding. A real saved read
   also remains pending.

Fix only genuine checker bugs revealed by a
recorded failing run; never edit self_test.py to
make a failure pass. Left for the owner: run the
commands in ARTIFACTS.md unedited and paste exact
stdout/exit.
