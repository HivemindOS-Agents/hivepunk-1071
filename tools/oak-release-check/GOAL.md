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
   (file first, then --json) - done in this
   step: fields repo/commit/url/package/
   disclosure, exact (case-sensitive) commit,
   one-trailing-LF disclosure rule, finding
   codes, JSON shape, and exit-code behaviour
   now match the code. Checker and self-test
   were carried unchanged.
4. ARTIFACTS.md recording runs - updated in
   this step (see ARTIFACTS.md).
5. Owner/runner direct run of
   `python3 self_test.py; echo exit=$?` and of
   the checker against the extracted example
   fixture, with exact stdout/exit pasted
   into ARTIFACTS.md - pending; a real saved
   read also remains pending.

This step ran nothing and no pass is claimed
for this step. Fix only genuine checker bugs
revealed by a recorded failing run; never edit
self_test.py to make a failure pass.
Left for the owner: run the commands in
ARTIFACTS.md unedited and paste exact
stdout/exit.
