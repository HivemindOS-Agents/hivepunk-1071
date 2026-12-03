# GOAL - oak-release-check (opp-1071-319)

Why chosen: opp-1071-319 asks for an offline checker
of a pinned OakAgentKit/oak release against a saved
read of @oakagentkit/addon, so a claim about that
pinned release can be checked mechanically without
network access. This tool does that for two local
JSON files.

Checkable goal: stdlib-only tool in
tools/oak-release-check/ that reads a release JSON
and an addon JSON, requires the pinned commit
edd889b3fdd0a0964533086d21d3e66d6801219b and the
exact URL https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b,
requires addon package @oakagentkit/addon with a
matching commit, prints per-check detail, exits 0
on MATCH, 1 on mismatch or unreadable, 2 on usage.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with documented schemas.
- [x] Exact pinned disclosure in README and code.
- [x] self_test.py: standalone, temp-dir fixtures
      only, no args, no network; covers MATCH,
      wrong commit/repo/package, empty files,
      missing version, unreadable/invalid JSON,
      extra keys, CLI exits 0/1/2 and JSON mode.
- [x] README.md: use, exact disclosure, untested.
- [ ] Owner local run recorded with exact stdout/exit
      (UNRUN in this step; no local pass claimed).

Tasks (4):
1. Pinned release vs saved addon checker with
   per-check output and exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, disclosure, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: oak_release_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No release or addon JSON is committed;
the self-test builds its fixtures in a temp dir.

Local run status: UNRUN - no execution was available
in this step, so `python3 self_test.py` has not
been run here, no stdout/exit are quoted, and no
pass is claimed or invented. Nothing fetched,
published or posted. The real contents of
@oakagentkit/addon and the pinned commit could not
be confirmed here (no saved read or network).

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this
folder and paste exact full stdout/exit; if it
fails, fix oak_release_check.py only (never
self_test.py or fixtures), rerun, and update this
ARTIFACTS section.
