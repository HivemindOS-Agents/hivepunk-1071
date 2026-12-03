# GOAL - oak-release-check

Checkable goal: an offline checker in
tools/oak-release-check/ that verifies a saved
read of @oakagentkit/addon declarations against
the pinned OakAgentKit/oak commit
edd889b3fdd0a0964533086d21d3e66d6801219b and
the exact disclosure text, prints findings, and
exits 0 when matching, 1 on any finding, 2 on
usage error, with a --json mode.

Done criteria:
- [x] Checker `oak_release_check.py` (stdlib only,
      no network) with pinned-commit, repository,
      package and exact-disclosure verification,
      declaration checks, findings, --json, and
      0/1/2 exits.
- [x] Standalone `self_test.py` with temp-dir
      fixtures only (fixture disclosure text is
      labelled test-only; no real addon read was
      fetched in this step). Supplied HivemindOS
      run 2026-12-03 10:35 UTC: state passed,
      29/29 checks; see ARTIFACTS.md for limits.
- [x] README with exact use, saved-read format
      and example commands, marked untested.
- [x] Supplied committed self-test run recorded
      in ARTIFACTS.md; no checker/self-test bug
      found, so no code or expected literals
      were changed in this step.
- [ ] Owner local run recorded with exact full
      stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder. Not run in
      this step; no local exit code or local
      pass is claimed here.

Tasks:
1. Pinned-commit, repository and package checks - done.
2. Exact disclosure comparison against a
   caller-supplied expected text file - done.
3. Declaration presence/duplicate/kind checks
   with findings and --json - done.
4. Record supplied self-test result in
   ARTIFACTS.md and update this GOAL - done in
   this step; checker and self-test unchanged.
5. Owner local run with exact stdout/exit and a
   real saved-read run at the pinned commit with
   the real disclosure text - pending.

ARTIFACTS: see ARTIFACTS.md in this folder.
Local run: UNRUN in this step. Supplied
HivemindOS self-test: passed 29/29 (see
ARTIFACTS.md). Left for the owner: run the
self-test and the example in README.md
unedited and paste exact stdout/exit and the
outputs.
