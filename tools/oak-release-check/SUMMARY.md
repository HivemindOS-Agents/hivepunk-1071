# SUMMARY - oak-release-check

## Plain-language reading

This tool checks a saved read of `@oakagentkit/addon`
against pinned OakAgentKit/oak commit
`edd889b3fdd0a0964533086d21d3e66d6801219b`.

The disclosure for that package at that commit is
**UNKNOWN**.

That is not a finding about the package. It means:
no exact disclosure text has been read and confirmed
from the pinned commit's public package files in any
step so far, so none is claimed here. Do not treat
the checker saying "ok" on a saved read as proof
about disclosure wording: it only checks repo, commit,
commit URL, package name, and that disclosure is a
non-empty string (or matches an expected-disclosure
file exactly when one is supplied).

Until the owner reads the pinned commit's public
package files and records the exact disclosure text
plus its source URL in `saved_read_real.json`, the
honest status stays UNKNOWN. With
`--check-provenance`, the checker explicitly flags
that state as `disclosure_unknown` instead of
letting it pass silently.

## How to run

Run in this folder:

~~~text
python3 self_test.py; echo exit=$?
python3 oak_release_check.py saved_read_real.json --json
python3 oak_release_check.py saved_read_real.json --check-provenance --json
~~~

- `saved_read_real.json --json`: checks repo/commit/
  url/package/disclosure fields only. UNKNOWN is a
  non-empty string, so this alone does not flag it.
- `saved_read_real.json --check-provenance --json`:
  also validates `_provenance` and is expected to
  exit 1 with `disclosure_unknown` while the
  disclosure is UNKNOWN.
- Exit codes: 0 clean, 1 findings, 2 usage error.

## Results status

- Supplied runner result (supplied data only, not
  run in this step): self-test passed 41/41,
  2026-12-03 15:30 UTC, run 47139262625.
- Direct runs in this step: **UNRUN**. No command
  was run here, no new pass is claimed, and no exact
  stdout/exit for the three commands above is
  recorded from this step.

## Left for the owner

Read the pinned commit's public package files,
complete `saved_read_real.json` with exact disclosure
text + source URL or keep UNKNOWN, run the three
commands unedited, paste exact stdout/exit into
ARTIFACTS.md, and add a one-line reference to this
SUMMARY.md in ARTIFACTS.md.
