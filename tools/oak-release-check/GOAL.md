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
   fixture (temp-dir only) - done; two supplied
   failures fixed in this step as test bugs
   (see ARTIFACTS.md), checker code unchanged.
3. ARTIFACTS.md recording the supplied run and
   that no re-run was performed in this step -
   done.
4. Owner/runner run of `python3 self_test.py;
   echo exit=$?` and of the checker against
   the example fixture and a real saved read,
   with exact stdout/exit pasted into
   ARTIFACTS.md - pending.

ARTIFACTS: supplied self-test 15/17 at
2026-12-03 12:30 UTC (run 47106294632); the
two failures are recorded there. No passing
re-run is claimed here. Fix only genuine
checker bugs revealed by a recorded failing
run; never edit self_test.py to make a failure
pass. Left for the owner: run the commands in
ARTIFACTS.md unedited and paste exact
stdout/exit.
