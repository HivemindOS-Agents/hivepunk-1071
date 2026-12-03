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
   49/49 at 2026-12-03 16:19 UTC, run
   47149184197, plus earlier 27/27 runs), and
   plainly states direct runs UNRUN.
5. Real saved-read fixture - saved_read_real.json
   carries every value with its source;
   disclosure is UNKNOWN because it could not
   be confirmed from here in earlier steps.
6. --check-provenance mode - added earlier:
   validates _provenance fields (value/source/
   status per repo/commit/url/package/disclosure,
   value match) and explicitly flags disclosure
   UNKNOWN as disclosure_unknown; self_test.py
   extended to cover it.
7. Owner direct runs of
   `python3 self_test.py; echo exit=$?`,
   `python3 oak_release_check.py saved_read_known.json --check-provenance --json`,
   `python3 oak_release_check.py saved_read_real.json --json` and
   `python3 oak_release_check.py saved_read_real.json --check-provenance --json`
   with exact full stdout/exit pasted into
   ARTIFACTS.md - pending (UNRUN). This step
   ran no command itself and claims no new
   pass; only the supplied 49/49 runner
   result is recorded.
8. SUMMARY.md plain-language reading - added:
   disclosure UNKNOWN until owner reads the
   pinned commit, how to run checker and
   --check-provenance, supplied 49/49 result
   (run 47149184197), direct runs still UNRUN.
9. saved_read_known.json - added earlier:
   clearly-labelled EXAMPLE saved-read with
   disclosure sourced from saved_read_example.json
   in this folder (not the real pinned fixture),
   complete _provenance, expected to pass
   --check-provenance (exit 0), in contrast to
   saved_read_real.json disclosure UNKNOWN
   (expected exit 1 with disclosure_unknown).
   self_test.py extended to cover it; README.md
   updated to contrast known vs UNKNOWN.
10. ARTIFACTS.md/SUMMARY.md known-vs-UNKNOWN update
   - done in this step: recorded supplied
    49/49 run 47149184197, added the known-vs-
    UNKNOWN line to SUMMARY.md, updated
    GOAL.md/README.md. This step ran no
    command itself, claims no new pass, and
    no exact full stdout/exit is claimed.
    ARTIFACTS.md was reconstructed from
    earlier records (its previous whole
    content was not supplied here), so the
    owner should verify it.

Fix only genuine checker bugs revealed by a
recorded failing run; never edit self_test.py to
make a failure pass. Left for the owner: read
the pinned commit's public package files,
complete saved_read_real.json with exact text +
source URL or keep UNKNOWN, run the commands in
ARTIFACTS.md unedited and paste exact stdout/exit.
