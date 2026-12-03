# GOAL - oak-release-check (opp-1071-319)

Why chosen: a pinned OakAgentKit/oak commit needs a
reproducible, offline way to verify a saved read of
@oakagentkit/addon against that exact commit, with the
package's disclosure text carried verbatim so it cannot
be silently paraphrased or dropped.

Checkable goal: stdlib-only tool in tools/oak-release-check/
that reads a saved key=value read of @oakagentkit/addon and
reports MATCH only when package=@oakagentkit/addon,
repo=https://github.com/OakAgentKit/oak, commit is
edd889b3fdd0a0964533086d21d3e66d6801219b, version and
disclosure are present, and (if given) disclosure equals
the expected text exactly; output includes the disclosure
verbatim. Exit 0 MATCH / 1 MISMATCH / 2 usage.

Done criteria:
- [x] Offline checker (stdlib only, no network, read-only)
      pinned to commit edd889b... with per-check detail.
- [x] Disclosure printed verbatim; optional exact-match
      via --expect-disclosure; JSON mode.
- [x] self_test.py: standalone, temp-dir fixtures only,
      no args, no network; covers match, every mismatch
      kind, parse errors, CLI exit codes.
- [x] README.md: use, saved-read format, untested areas.
- [x] Supplied runner self-test recorded (see ARTIFACTS).
- [ ] Owner local runs recorded with exact stdout/exit
      (UNRUN in this step; no local pass claimed).

Tasks (4):
1. Pinned offline checker + verbatim disclosure - done.
2. Standalone temp-fixture self-test - done.
3. README (use + untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: oak_release_check.py,
self_test.py, README.md, GOAL.md (this file, including
this ARTIFACTS section; a separate ARTIFACTS.md would
be a 5th file and is not committed). Existing
examples/saved_read.txt in the folder is unchanged.
Tested commit: edd889b3fdd0a0964533086d21d3e66d6801219b
(OakAgentKit/oak, https://github.com/OakAgentKit/oak).
Runner record (supplied, not a local run): selfTest
state=passed, ranAt 2026-12-03 02:40 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47021592580,
output tail exactly as supplied ending:
'ok: CLI exits 2 on unknown flag' then
'Results: 25/25 checks passed'. Full stdout and numeric
exit=$? were not in the supplied output and are not
invented. No failing output exists, so no fix was
applied and no test expectations were changed.
Local run status: UNRUN - no execution was available in
this step, so neither requested local command has been
run here and no local stdout, exit or pass are claimed.
Checker on examples/saved_read.txt: note from reading the
supplied file (not a run) - it has package/repo/commit/
version but no disclosure line, so the expected verdict
by required-keys logic is MISMATCH (missing disclosure);
the owner run will confirm or correct this. Nothing
fetched, published or posted.

Exact owner commands:

~~~text
python3 self_test.py; echo exit=$?
python3 oak_release_check.py examples/saved_read.txt; echo exit=$?
~~~

Left for owner: run those commands unedited in this
folder and paste exact full stdout/exit; if either
fails, fix oak_release_check.py only (never self_test.py
or fixtures), rerun, and update this ARTIFACTS section.
