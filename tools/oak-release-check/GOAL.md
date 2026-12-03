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
   fixture (temp-dir only) - done; the two
   earlier supplied failures were fixed as
   test bugs, checker unchanged.
3. ARTIFACTS.md recording supplied runs - done
   (see ARTIFACTS.md). This step records the
   supplied 17/17 run 47108984202 and found
   no genuine checker bug to fix.
4. Owner/runner direct run of
   `python3 self_test.py; echo exit=$?` and of
   the checker against the extracted example
   fixture, with exact stdout/exit pasted
   into ARTIFACTS.md - partially done via the
   supplied runner run; a separate direct
   checker invocation and a real saved read
   remain pending.
5. Reconcile README.md with the current
   checker (it describes a repository/
   declarations schema and library API that
   the current code does not implement) -
   pending, noted in ARTIFACTS.md.

ARTIFACTS: supplied self-test 17/17 passed at
2026-12-03 12:47 UTC (run 47108984202). No
pass is claimed beyond that supplied run, and
no separate direct CLI run is claimed here.
Fix only genuine checker bugs revealed by a
recorded failing run; never edit self_test.py
to make a failure pass. Left for the owner:
run the commands in ARTIFACTS.md unedited and
paste exact stdout/exit, then reconcile
README.md.
