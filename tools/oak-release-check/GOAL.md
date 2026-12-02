# GOAL - oak-release-check

Checkable goal: a small self-tested offline checker in
tools/oak-release-check/ that compares a saved read of
@oakagentkit/addon against the pinned OakAgentKit/oak commit
edd889b3fdd0a0964533086d21d3e66d6801219b and reports MATCH /
MISMATCH / UNKNOWN with the exact unofficial-checker
disclosure, without fetching live data.

Pinned commit: edd889b3fdd0a0964533086d21d3e66d6801219b
(https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b)
Saved read example: examples/saved_read.txt (package, repo,
commit, version=0.0.0-example). The example version is a
fixture, not a claim about a real published version.

Done criteria:
- [x] oak_release_check.py: stdlib only, no network, no
      subprocess; reads only the saved file named on the CLI.
- [x] Compares saved commit/package/repo against the pinned
      values; reports MATCH, MISMATCH, or UNKNOWN (unreadable
      or unparseable saved read) without crashing.
- [x] Every report carries the exact disclosure: unofficial
      checker, not affiliated with / endorsed by OakAgentKit,
      does not fetch live data, does not prove a published
      release is official.
- [x] Text and --json output; exit 0 match, 1 mismatch/gap,
      2 usage/unreadable (as implemented and self-tested).
- [x] self_test.py: offline, no args, no network, temp files
      only, runs standalone in this folder with stdlib only.
- [x] README.md: usage, disclosure, worked example, and what
      is untested.
- [x] Runner run of `python3 self_test.py; echo exit=$?`
      recorded in ARTIFACTS.md: 32/32 checks passed, runner
      state=passed 2026-12-02 22:52 UTC (run 46989164671).
      Full stdout / exit=$? line not in provided runner output.
- [ ] Owner run of `python3 oak_release_check.py
      examples/saved_read.txt; echo exit=$?` pasted with
      exact stdout/exit and verdict/disclosure checked by
      hand (UNRUN locally in this step; no output claimed).
- [ ] Real saved read supplied and reviewed (UNTESTED: only
      the synthetic example saved read is in the folder).
- [x] ARTIFACTS.md with files present, tested commit,
      runner pass record (32/32, run 46989164671),
      saved-read run as UNRUN, live registry as UNTESTED,
      and exact owner commands.

Tasks:
1. Offline saved-read parser - done.
2. Pinned commit/package comparison (MATCH/MISMATCH/UNKNOWN) - done.
3. Exact unofficial disclosure in every report - done.
4. Text/--json output + exit codes - done.
5. Standalone self-test - done, runner 32/32 passed.
6. ARTIFACTS.md - done (runner pass recorded; saved-read
   example run UNRUN locally, awaiting owner).
7. Owner runs of both exact commands with stdout/exit pasted
   and hand-checked - pending.
8. Real saved read - awaiting owner.
