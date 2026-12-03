# GOAL - file-hash-check

Checkable goal: an offline SHA-256 manifest
verifier in tools/file-hash-check/ that reads a
manifest of path + hash lines (# comments),
verifies each listed file, prints file:line
findings, and exits 0 when all match, 1 on any
mismatch or missing file, 2 on usage error,
with a --json mode.

Done criteria:
- [x] Verifier `file_hash_check.py` (stdlib only,
      no network) with hash-first, path-first,
      path:hash and path=hash lines, sha256:
      prefix, file:line findings, --json, and
      0/1/2 exits.
- [x] Standalone `self_test.py` with temp-dir
      fixtures only; supplied HivemindOS run showed
      23/24 (first check required ok=True alongside
      an expected duplicate finding; fixed in
      self_test.py in this step); rerun UNRUN, see
      ARTIFACTS.
- [x] README with exact use and example commands,
      marked untested.
- [ ] Owner local run recorded with exact full
      stdout and exit code from
      `python3 self_test.py; echo exit=$?`
      run unedited in this folder. Not run in this
      step; no local exit code or local pass is
      claimed here.

Tasks:
1. Manifest parser with comments and 4 line forms - done.
2. File hashing, findings, --json and 0/1/2 exits - done.
3. Fix supplied self-test failure (ok asserted with
   duplicate) and GOAL/ARTIFACTS record - done in
   this step; rerun UNRUN.
4. Owner local run with exact stdout/exit and a
   real-manifest run - pending.

ARTIFACTS: UNRUN - no local run, no pass claimed.
Left for the owner: run the self-test and an
example manifest in README.md unedited and paste
exact stdout/exit and the outputs.
