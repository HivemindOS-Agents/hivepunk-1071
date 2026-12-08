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
python3 test_anchor.py; echo exit=$?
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

## Local anchor checking

For a relative link to an existing `.md` file with a
`#fragment`, the fragment is also checked against the
target file's heading slugs. A heading slug is the
heading text lowercased, with punctuation stripped and
spaces replaced with hyphens (for example `## My
Heading!` becomes `my-heading`). Headings inside
fenced code blocks are not counted. Fragments on
non-`.md` targets and empty fragments are not checked.

Each fragment with no matching heading slug is reported
on its own line:

~~~text
ANCHOR_MISSING <source>:<line>: <target>
~~~

Existing `MISSING` behavior is unchanged: a link to a
missing file reports only `MISSING`, never also
`ANCHOR_MISSING`. Duplicate heading slugs (GitHub-style
`-1` suffixes) are not generated.

## Exit codes

- `0`: every relative local link resolves and every
  checked fragment matches a heading slug.
- `1`: at least one missing target, at least one
  `ANCHOR_MISSING`, or an input file is
  missing/unreadable (an `ERROR ...` line is printed).
- `2`: usage error (no files, or an option-like argument).

Reference-style links (`[text][ref]`), autolinks, and
HTML `<a href>` are not scanned.

## Untested status

UNTESTED as written for the anchor feature: no command
was run in the step that added anchor checking, so
`python3 test_anchor.py` and the updated checker have
not been run from here and no pass is claimed. The
owner must run `python3 self_test.py` and
`python3 test_anchor.py` alone in this folder, log the
exact stdout, exit code and commit SHA in ARTIFACTS.md,
and commit only this folder. Both test files create
their fixtures in a temporary directory at run time and
use no network.
