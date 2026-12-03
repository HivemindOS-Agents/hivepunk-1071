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
   this step: this step ran nothing and
   claims no pass; supplied runner pass
   recorded (27/27, 2026-12-03 14:24 UTC,
   run 47126238282, tail output preserved).
5. Real saved-read fixture - added in this
   step as saved_read_real.json, with every
   value recorded with its source and
   disclosure as UNKNOWN, because the pinned
   commit's public package files could not
   be read from here in this step. A real
   disclosure read remains pending.
6. Owner/runner direct runs of
   `python3 self_test.py; echo exit=$?` and
   `python3 oak_release_check.py saved_read_real.json --json`
   (and the earlier saved_read_example.json
   --json), with exact full stdout/exit
   pasted into ARTIFACTS.md - pending.

Fix only genuine checker bugs revealed by a
recorded failing run; never edit self_test.py to
make a failure pass. Left for the owner: read
the pinned commit's public package files,
complete saved_read_real.json, run the commands
in ARTIFACTS.md unedited and paste exact
stdout/exit.
