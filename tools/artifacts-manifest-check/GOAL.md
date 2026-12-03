# GOAL - artifacts-manifest-check

Why chosen: earlier tools in this repository each
carry an ARTIFACTS record marking whether their
self-test was actually run, and several check-ins
have had to re-check that record by hand. This
tool automates that reading: it checks an
ARTIFACTS.md-like manifest for tool entries
missing required files, UNRUN markers, and broken
local paths.

Checkable goal: stdlib-only, offline tool in
tools/artifacts-manifest-check/ that checks a
manifest file for entries (`tools/<name>`
references) whose folder lacks self_test.py,
README.md or GOAL.md, for UNRUN markers, and for
broken local paths (Markdown-link targets and
backtick paths, resolved relative to the manifest
directory), printing file:line findings and
exiting 0 when clean, 1 on findings or unreadable
input, 2 on usage, with a --json mode.

Done criteria:
- [x] Offline checker (stdlib only, no network,
      read-only) with the three check classes and
      named finding types above.
- [x] Self-test: standalone, temp-dir fixtures
      only, no args, no network; covers clean
      manifest, missing required files, missing
      folder, UNRUN, broken Markdown and backtick
      paths, external/fragment links ignored,
      duplicate refs, invalid UTF-8, missing
      file/directory, CLI exits 0/1/2, JSON.
- [x] README.md: use, formats, untested.
- [ ] Owner local run recorded with exact
      stdout/exit (UNRUN in this step; no local
      pass claimed).

Tasks (4):
1. Manifest checker with file:line findings and
   exit 0/1/2 - done.
2. Standalone temp-fixture self-test - done.
3. README (use, untested) and this GOAL - done.
4. Owner local run with exact stdout/exit - pending.

## ARTIFACTS

Files committed in this step: artifacts_manifest_check.py,
self_test.py, README.md, GOAL.md (this file,
including this ARTIFACTS section; a separate
ARTIFACTS.md would be a 5th file and is not
committed). No fixture files are committed; the
self-test builds its fixtures in a temp dir.

Local run status: UNRUN - no execution was available
in this step, so `python3 self_test.py` has not
been run here, no stdout/exit are quoted, and no
pass is claimed or invented. Nothing fetched,
published or posted.

Exact owner command:

~~~text
python3 self_test.py; echo exit=$?
~~~

Left for owner: run that command unedited in this
folder and paste exact full stdout/exit; if it
fails, fix artifacts_manifest_check.py only (never
self_test.py or fixtures), rerun, and update this
ARTIFACTS section.
