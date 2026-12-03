# GOAL - oak-release-check

Why chosen: opp-1071-319 calls for an offline
checker of a pinned OakAgentKit/oak release against
a saved read of @oakagentkit/addon, with the exact
disclosure. This tool is that checker: it turns a
saved read plus exact expected disclosure text into
a match/mismatch verdict with named findings.

Checkable goal: stdlib-only tool in
tools/oak-release-check/ pinned to commit
edd889b3fdd0a0964533086d21d3e66d6801219b that
compares a saved read of @oakagentkit/addon
(JSON with a disclosure field, or verbatim plain
text) against caller-supplied exact disclosure
text, flags disclosure/name/commit mismatches by
type, and exits 0 on exact match, 1 on mismatch or
unreadable input, 2 on usage, with a --json mode.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) pinned to the stated commit and
      expected package.
- [x] Exact comparison: no stripping or case
      folding; trailing whitespace differences are
      mismatches. Expected disclosure supplied by
      the caller, never invented.
- [x] Self-test: standalone, temp-dir fixtures
      only, no args, no network; covers exact
      match, wording/whitespace mismatch, name and
      commit mismatch, absent commit, text and JSON
      reads, empty inputs, invalid JSON/UTF-8/
      missing file/directory, CLI exits 0/1/2, JSON.
- [x] README.md: use, formats, untested.
- [ ] Owner local run recorded with exact
      stdout/exit (UNRUN in this step; no local
      pass claimed).

Tasks (4):
1. Oak release checker with exact disclosure
   comparison and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, formats, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: oak_release_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No fixture files are committed; the
self-test builds its fixtures in a temp dir.

Local run status: UNRUN - no execution was available
in this step, so `python3 self_test.py` has not
been run here, no stdout/exit are quoted, and no
pass is claimed or invented. The real disclosure
text at the pinned commit was not available here
and is not quoted anywhere in these files. Nothing
fetched, published or posted.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this
folder and paste exact full stdout/exit; if it
fails, fix oak_release_check.py only (never
self_test.py or fixtures), rerun, and update this
ARTIFACTS section.
