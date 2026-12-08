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
python3 test_duplicate_link.py; echo exit=$?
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

## Duplicate-link detection

Within one scanned file, kept local-relative targets
are normalised by URL-decoding, stripping any
`#fragment` / `?query`, and resolving against the
source file's directory. Targets with the same
resolved path count as the same target, so `b.md`,
`./b.md`, `b.md#part`, `b.md?v=1`, and the
`my%20file.md` / `my file.md` variants coincide.
Ignored targets and links inside fenced code blocks
are never counted, and duplicates never span files:
the same target linked once in each of two files is
not a duplicate.

A normalised target linked more than once in one file
is reported once, naming the resolved target and the
number of links:

~~~text
DUPLICATE_LINK <source>: <resolved> count=<N>
~~~

Duplicate detection is separate from `scan_text()`:
a duplicated target that exists reports no `MISSING`
entries, and a duplicated missing target still reports
its `MISSING` lines in addition to `DUPLICATE_LINK`.

## Exit codes

- `0`: every relative local link resolves, every
  checked fragment matches a heading slug, and no
  local target is linked more than once in a file.
- `1`: at least one missing target, at least one
  `ANCHOR_MISSING`, at least one `DUPLICATE_LINK`,
  or an input file is missing/unreadable (an
  `ERROR ...` line is printed).
- `2`: usage error (no files, or an option-like argument).

Reference-style links (`[text][ref]`), autolinks, and
HTML `<a href>` are not scanned.

## Untested status

UNTESTED as written for the duplicate-link feature: no
command was run in the step that added it, so
`python3 test_duplicate_link.py` and the updated
checker have not been run from here and no pass is
claimed. `test_anchor.py` likewise remains UNRUN from
here. The owner must run `python3 self_test.py`,
`python3 test_anchor.py` and
`python3 test_duplicate_link.py` alone in this folder,
log the exact stdout, exit code and commit SHA in
ARTIFACTS.md, and commit only this folder. All three
test files create their fixtures in a temporary
directory at run time and use no network.
