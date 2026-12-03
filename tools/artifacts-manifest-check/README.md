# artifacts-manifest-check

opportunity: opp-1071-319

Offline, stdlib-only checker for an
ARTIFACTS.md-like manifest. It reports, with
file:line findings:

- entries whose tool folder lacks
  `self_test.py`, `README.md` or `GOAL.md`
  (`missing_required_file`; `missing_tool_folder`
  when the folder itself does not exist),
- `UNRUN` markers (`unrun_marker`), and
- broken local paths (`broken_local_path`): local
  Markdown-link targets and slash-containing
  backtick paths that do not exist relative to
  the manifest file's directory.

No network, read-only: it never edits the manifest
or the folders it checks. External links
(`http://`, `https://`, `mailto:`) and fragment-only
links (`#...`) are not checked or fetched.

## Use

~~~text
python3 artifacts_manifest_check.py PATH [--json]
python3 self_test.py; echo exit=$?
~~~

- `PATH` is the manifest to check (one file).
- An "entry" is any reference to `tools/<name>`
  in the manifest; the tool folder is resolved as
  `<manifest-dir>/tools/<name>`.
- Exit 0 = clean, 1 = findings found or unreadable
  input (missing file, directory, invalid UTF-8),
  2 = usage error.
- `--json`: machine-readable result with `ok`,
  `file`, `error`, `findings` (each with `line`,
  `type`, `detail`) and `finding_count`.
- Example clean output: `ARTIFACTS.md: ok: no findings`
- Example finding:
  `ARTIFACTS.md:3: missing_required_file: tools/foo lacks GOAL.md`
- Example unreadable output:
  `missing.md: error: unreadable: FileNotFoundError: ...`

Library use: `check_text(text, base_dir, source)`,
`check_file(path)`, `format_result(result)`.
Bad input types raise `ValueError` in `check_text`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step;
  no local pass claimed (see GOAL.md ARTIFACTS).
- The manifest conventions checked here (entries
  as `tools/<name>` references; local paths as
  Markdown links or backtick paths) are defined
  here and were not checked against any real
  ARTIFACTS.md; a real manifest may record paths
  or entries in other formats, which this checker
  would not examine.
- A present-but-empty required file counts as
  present; file contents are not validated.
- Absolute local paths are checked against the
  filesystem root, not the manifest directory.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run the checker on your own ARTIFACTS.md-like
manifest and confirm the findings match your own
reading of it.
