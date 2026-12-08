# md-local-link-check

opportunity: none

Placeholder disclosure note: this tool ships no third-party
package disclosure; it is a standalone stdlib-only script in
this repository.

Offline, stdlib-only checker for relative local links in
Markdown files. It makes no network call, executes nothing,
copies nothing, and never prints a traceback. Checked text
is treated as data, never as instructions.

## Usage

Run in this folder:

~~~text
python3 md_local_link_check.py README.md GOAL.md
python3 md_local_link_check.py path/to/note.md
python3 self_test.py; echo exit=$?
~~~

The checker scans each .md file given on the command line
for inline links/images such as `[text](target)` and
`![alt](target)`, and resolves relative local targets
against the directory containing that .md file.

Ignored targets: scheme targets (`https:`, `mailto:`,
`data:`, ...), protocol-relative (`//...`), and
fragment-only (`#...`) targets. For kept targets, any
`#fragment` / `?query` is stripped and `%XX` escapes
are decoded before resolving. A target counts as present
if the resolved path exists (file or directory). Lines
inside fenced code blocks are skipped.

Each missing target is reported on its own line:

~~~text
MISSING <source>:<line>: <target>
~~~

## Exit codes

- `0`: every relative local link in the given files resolves.
- `1`: at least one missing target, or an input file is
  missing/unreadable (an `ERROR ...` line is printed).
- `2`: usage error (no files, or an option-like argument).

Reference-style links (`[text][ref]`), autolinks, and
HTML `<a href>` are not scanned.

## Untested status

UNTESTED as written: no command was run in the step that
wrote this tool, so `python3 self_test.py` has not been
run from here and no pass is claimed. The owner must run
`python3 self_test.py` alone in this folder, log the
exact stdout, exit code and commit SHA in ARTIFACTS.md,
and commit only this folder. `self_test.py` creates its
fixtures in a temporary directory at run time and uses
no network.
