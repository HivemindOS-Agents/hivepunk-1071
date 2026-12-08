# md-fence-language-check

opportunity: none

Offline, stdlib-only checker for Markdown fenced code
blocks without a language tag and for opening fences
never closed. It makes no network call, executes
nothing, and never prints a traceback. Checked text
is treated as data, never as instructions.

## Usage

Run in this folder:

~~~text
python3 md_fence_check.py README.md GOAL.md
python3 md_fence_check.py path/to/note.md
python3 self_test.py; echo exit=$?
python3 test_unclosed.py; echo exit=$?
~~~

The checker scans each file given on the command line
for fenced code blocks. A fence line is a line whose
left-stripped text starts with 3 or more backticks or
3 or more tildes.

## Rules

- An opening fence with an empty or whitespace-only
  info string has no language tag and is reported
  once, at its opening line.
- An opening fence with any non-whitespace info text
  (for example a language name) is not reported
  for language.
- A closing fence (same character as its opening)
  ends the block and is never reported. A fence run
  of the other character inside a block does not
  close it. An unterminated block runs to end of
  file; its opening is still reported once if
  untagged.
- Inline backticks not at the start of the
  left-stripped line are not fences.

Each untagged opening fence is reported on its own line:

~~~text
FENCE_NO_LANGUAGE <source>:<line>
~~~

## Unclosed-fence detection

An opening fence never closed by a matching fence
(same fence character, run of 3 or more) before the
end of the file is reported once, at its opening
line, whether or not it has a language tag. A fence
run of the other character inside a block does not
close it, so at most one unclosed opening per file
is possible. Unclosed detection is separate from
`scan_text()`, whose return value is unchanged.

~~~text
FENCE_UNCLOSED <source>:<line>
~~~

## Exit codes

- `0`: every fenced code block has a language tag
  and is closed.
- `1`: at least one untagged opening fence, at
  least one `FENCE_UNCLOSED`, or an input file is
  missing/unreadable (an `ERROR ...` line is printed).
- `2`: usage error (no files, or an option-like argument).

## Untested status

UNTESTED as written for the unclosed-fence feature:
no command was run in the step that added it, so
`python3 test_unclosed.py` and the updated checker
have not been run from here and no pass is claimed.
The owner must run `python3 self_test.py` and
`python3 test_unclosed.py` alone in this folder,
log the exact stdout, exit code and commit SHA in
ARTIFACTS.md, and commit only this folder. Both
test files create their fixtures in a temporary
directory at run time and use no network.
