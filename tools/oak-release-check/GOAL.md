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
   earlier steps with supplied runner passes;
   NOT updated in the --check-provenance step:
   its current content was not supplied in
   that step and the 4-file limit required
   whole-file repeats. Owner to paste the new
   exact stdout/exit there.
5. Real saved-read fixture - saved_read_real.json
   carries every value with its source;
   disclosure is UNKNOWN because it could not
   be confirmed from here in earlier steps.
6. --check-provenance mode - added in this step:
   validates _provenance fields (value/source/
   status per repo/commit/url/package/disclosure,
   value match) and explicitly flags disclosure
   UNKNOWN as disclosure_unknown; self_test.py
   extended to cover it (real fixture flagged,
   clean provenance clean, missing/mismatched
   flagged, CLI exit 1/duplicated-flag exit 2).
   No direct run was done in this step and no
   pass is claimed for it.
7. Owner direct runs of
   `python3 self_test.py; echo exit=$?`,
   `python3 oak_release_check.py saved_read_real.json --json`
   and `python3 oak_release_check.py saved_read_real.json --check-provenance --json`
   with exact full stdout/exit pasted into
   ARTIFACTS.md - pending.

Fix only genuine checker bugs revealed by a
recorded failing run; never edit self_test.py to
make a failure pass. Left for the owner: read
the pinned commit's public package files,
complete saved_read_real.json with exact text +
source URL or keep UNKNOWN, run the commands in
ARTIFACTS.md unedited and paste exact stdout/exit.
