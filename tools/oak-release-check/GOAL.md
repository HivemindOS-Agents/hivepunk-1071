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
4. ARTIFACTS.md recording runs - done in earlier
   steps: records --check-provenance finding
   codes (missing_provenance, bad_provenance,
   missing_provenance_field,
   bad_provenance_field, provenance_mismatch,
   disclosure_unknown), the expected
   disclosure_unknown firing on
   saved_read_real.json, supplied runner
   records (41/41 at 2026-12-03 15:14 UTC,
   run 47135984403, 41/41 at 2026-12-03
   15:30 UTC, run 47139262625, 41/41 at
   2026-12-03 15:46 UTC, run 47142607689,
   plus earlier 27/27 runs), and plainly states
   direct runs UNRUN. Updated in this step to
   add a one-line reference to SUMMARY.md and
   its plain-language disclosure reading for
   @oakagentkit/addon at pinned commit -
   done; note its previous content was not
   supplied in this step, so ARTIFACTS.md was
   reconstructed from earlier records and
   the owner should verify it.
5. Real saved-read fixture - saved_read_real.json
   carries every value with its source;
   disclosure is UNKNOWN because it could not
   be confirmed from here in earlier steps.
6. --check-provenance mode - added earlier:
   validates _provenance fields (value/source/
   status per repo/commit/url/package/disclosure,
   value match) and explicitly flags disclosure
   UNKNOWN as disclosure_unknown; self_test.py
   extended to cover it. No direct run was done
   in that step or in later doc steps and no
   pass is claimed for them.
7. Owner direct runs of
   `python3 self_test.py; echo exit=$?`,
   `python3 oak_release_check.py saved_read_real.json --json`
   and `python3 oak_release_check.py saved_read_real.json --check-provenance --json`
   with exact full stdout/exit pasted into
   ARTIFACTS.md - pending (UNRUN). This step
   ran no command itself and claims no new
   pass.
8. SUMMARY.md plain-language reading - added:
   disclosure UNKNOWN until owner reads the
   pinned commit, how to run checker and
   --check-provenance, supplied 41/41 result
   (run 47139262625), direct runs still UNRUN.
9. saved_read_known.json - added in this step:
   clearly-labelled EXAMPLE saved-read with
   disclosure sourced from saved_read_example.json
   in this folder (not the real pinned fixture),
   complete _provenance, expected to pass
   --check-provenance (exit 0), in contrast to
   saved_read_real.json disclosure UNKNOWN
   (expected exit 1 with disclosure_unknown).
   self_test.py extended to cover it; README.md
   updated to contrast known vs UNKNOWN. This
   step ran no command itself, claims no new
   pass, and the three direct runs (self_test,
   saved_read_known.json --check-provenance --json,
   saved_read_real.json --check-provenance --json)
   are UNRUN with no exact stdout/exit claimed.
   ARTIFACTS.md/SUMMARY.md were not supplied whole
   in this step, so they were not updated here.

Fix only genuine checker bugs revealed by a
recorded failing run; never edit self_test.py to
make a failure pass. Left for the owner: read
the pinned commit's public package files,
complete saved_read_real.json with exact text +
source URL or keep UNKNOWN, run the commands in
ARTIFACTS.md unedited and paste exact stdout/exit,
update SUMMARY.md with the known-vs-UNKNOWN line.
