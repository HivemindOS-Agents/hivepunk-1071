# heading-check

opportunity: opp-1071-319

Offline, stdlib-only checker for Markdown heading
hierarchy. It reports hierarchy problems by line
number. No network, read-only: it never edits the
file it scans.

## Use

~~~text
python3 heading_check.py PATH [--json]
python3 self_test.py; echo exit=$?
~~~

- Exit 0 = clean, 1 = issues found or file
  unreadable, 2 = usage error.
- Example output:
  `line 3: level_skip: H3 after H1 skips a level`
- `--json`: machine-readable counts and issues.

## What is checked

ATX headings (`#` to `######`, up to 3 leading
spaces, followed by a space or end of line):

1. No level skip greater than 1: an H3 directly
   after an H1 (or H2 after H4 going deeper, etc.)
   is an issue. Going back up to a shallower level
   is always fine.
2. A single H1: no H1 at all is `missing_h1`; each
   H1 after the first is `multiple_h1`.
3. No empty headings: `#` or `## ##` with no text
   is `empty_heading`.

Headings inside fenced code blocks (backtick or
tilde fences) are ignored. Closing hash runs
(`## B ##`) are stripped before reading the text.

Library use: `extract_headings(text)`,
`check_text(text)`, `check_file(path)`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no
  local pass claimed (see GOAL.md ARTIFACTS section).
- Setext headings (text underlined with `===` or
  `---`) are NOT recognised: a document using only
  setext headings will report `missing_h1`. Untested
  against any real-world document set.
- HTML headings (`<h1>`), headings inside blockquotes
  (`> # ...`), and indented code blocks other than
  the 4-space non-heading rule are not specifically
  handled and untested.
- An unclosed code fence swallows the rest of the
  file (headings after it are ignored) by design;
  not separately tested.
- Large files were not performance-tested.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then run
the checker on this folder's README.md and GOAL.md
and confirm the reported counts match your reading
of their headings.
