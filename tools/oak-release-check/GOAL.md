# GOAL - oak-release-check

Checkable goal: a small self-tested offline checker in tools/
verifies a pinned OakAgentKit/oak commit against a saved/named
read of @oakagentkit/addon package metadata, so a release can
be checked against its pin without any live fetch.

Pinned target (opp-1071-319):
- Repo: https://github.com/OakAgentKit/oak
- Commit: edd889b3fdd0a0964533086d21d3e66d6801219b
- Package: @oakagentkit/addon

Done criteria:
- [x] oak_release_check.py: stdlib only, no network, no
      subprocess, no system changes; reads only a user-supplied
      saved metadata file (JSON or key: value / key=value text).
- [x] Reports MATCH / MISMATCH / UNKNOWN: MATCH only when the
      saved read names the pinned repo, the pinned commit, and
      the package @oakagentkit/addon; any present-but-different
      value is MISMATCH; missing/unreadable evidence is UNKNOWN.
- [x] Exact unofficial disclosure printed in every report.
- [x] self_test.py: offline, no args, no network, temp files
      only, with MATCH/MISMATCH/UNKNOWN fixtures. Runner record
      supplied at step start: 32/32 passed (run 46966140764);
      not re-run locally in later documentation steps.
- [x] examples/fixtures.json: three synthetic saved reads
      (matching-commit, mismatched-commit, missing-field),
      with expected MATCH/MISMATCH/UNKNOWN outputs in README.
- [x] examples/saved_read.txt: key=value text-format saved
      read naming pinned repo/commit/package, with expected
      MATCH output in README. Added in this step; owner run
      still pending (UNRUN here, no pass claimed).
- [x] ARTIFACTS.md: files present, saved_read.txt example
      with expected MATCH output, self-test as UNRUN locally
      (no pass claimed), live registry as UNTESTED, and exact
      owner commands `python3 self_test.py; echo exit=$?` and
      `python3 oak_release_check.py examples/saved_read.txt; echo exit=$?`.
- [ ] Owner local run of `python3 self_test.py; echo exit=$?`
      pasted with exact stdout/exit in README.md (UNRUN in
      documentation steps; runner result, if any, is in
      SELFTEST_OUTPUT.md written by HivemindOS).
- [ ] Owner run of `python3 oak_release_check.py examples/saved_read.txt; echo exit=$?`
      pasted with exact stdout/exit (UNRUN in this step;
      README/ARTIFACTS output is expected, not logged
      local stdout).
- [ ] Check against a real saved read of @oakagentkit/addon
      metadata (UNTESTED: no real saved read supplied).
- [ ] Live GitHub/npm verification (UNTESTED by design: this
      tool never fetches live data).

Tasks:
1. Saved-metadata parser (JSON + key/value text) - done.
2. Pin comparison with MATCH/MISMATCH/UNKNOWN - done.
3. Exact disclosure wording in output - done.
4. Self-test fixtures + CLI exit codes - done.
5. Run-record step: requested local run recorded as UNRUN in
   README.md/ARTIFACTS.md, no code changed - done.
6. Examples step: three synthetic fixtures + README example
   outputs, live UNTESTED, local UNRUN - done.
7. Text-format example step: examples/saved_read.txt +
   README expected MATCH output + ARTIFACTS.md, code
   unchanged, local UNRUN - done.
8. ARTIFACTS.md step: files present, saved_read.txt example,
   self-test UNRUN locally (no pass claimed), live registry
   UNTESTED, exact owner commands recorded; GOAL.md status
   updated to match, no checker code changed - done.
9. Real saved-read check - awaiting owner.
