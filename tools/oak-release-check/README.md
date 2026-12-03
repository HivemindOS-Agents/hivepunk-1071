# oak-release-check

opportunity: opp-1071-319

## Exact disclosure

Pinned: https://github.com/OakAgentKit/oak@edd889b3fdd0a0964533086d21d3e66d6801219b

That URL is the only release this checker accepts.
It is an unofficial, offline check of a saved read
of `@oakagentkit/addon` against that pinned Oak
release. It does not fetch the repository or the
package, and it does not claim the pinned release
is official, complete, or endorsed.

Offline, stdlib-only checker. No network, read-only:
it reads two local JSON files and never edits them.

## Use

~~~text
python3 oak_release_check.py RELEASE.json ADDON.json [--json]
python3 self_test.py; echo exit=$?
~~~

- Exit 0 = MATCH (both files match the pin), 1 =
  MISMATCH or unreadable file, 2 = usage error.
- `--json`: machine-readable verdict and per-check
  `ok`/`actual` detail.
- Save the two JSON reads locally first, then point
  the checker at them. How you saved them is outside
  this tool and is not checked.

## What is checked

Release file: `repo` is exactly `OakAgentKit/oak`,
`pinned_commit` is exactly
`edd889b3fdd0a0964533086d21d3e66d6801219b` (40
lowercase hex), and `pinned_url` is exactly the
URL in the disclosure above. Extra keys are allowed.

Addon file (saved read of `@oakagentkit/addon`):
`package` is exactly `@oakagentkit/addon`,
`pinned_commit` matches the release commit,
`version` and `read_at` are non-empty strings, and
`files` is a non-empty list of non-empty strings.
Extra keys are allowed. Cross-check: addon commit
must equal release commit.

Library use: `check_release(data)`,
`check_addon(data, release_commit)`,
`check_pair(release, addon)`,
`check_files(release_path, addon_path)`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no
  local pass claimed (see GOAL.md ARTIFACTS section).
- The real contents of `@oakagentkit/addon` could not
  be confirmed here: no saved read, repository, or
  network access was available in this step. The JSON
  schema above is defined by this tool; if a real
  saved read uses different key names, this checker
  will report MISMATCH and the schema must be revised
  from that read, not assumed.
- Whether the pinned commit exists, what it contains,
  or whether it corresponds to any release, tag, or
  package version was not checked and is not claimed.
- Authenticity, licensing, and safety of any saved
  read are not checked.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then save
(or supply) a real read of `@oakagentkit/addon` and
a release manifest for the pinned URL above, run
the checker on them, and confirm the verdict matches
your own reading of the two files.
