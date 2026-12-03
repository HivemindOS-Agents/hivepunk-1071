# text-encoding-check

opportunity: opp-1071-319

Offline, stdlib-only checker for text files. It
reports, with file:line findings:

- `invalid_utf8`: bytes that are not valid UTF-8
  (line = line containing the first bad byte;
  line checks are then skipped),
- `utf8_bom`: a UTF-8 byte-order mark
  (EF BB BF) at the start of the file,
- `mixed_line_endings`: both CRLF and bare LF
  endings in one file (reported once, at the
  first line using the second style; a file
  using only one style is clean),
- `trailing_whitespace`: a space or tab at the
  end of a line (reported per line),
- `unreadable`: the file cannot be read
  (missing file, directory, permission error).

No network, read-only: it never edits the file
it checks. A missing final newline is not
flagged.

## Use

~~~text
python3 text_encoding_check.py PATH [--json]
python3 self_test.py; echo exit=$?
~~~

- `PATH` is the one text file to check.
- Exit 0 = clean, 1 = findings found or
  unreadable input, 2 = usage error.
- `--json`: machine-readable result with `ok`,
  `file`, `error`, `findings` (each with `line`,
  `type`, `detail`) and `finding_count`.
- Example clean output: `notes.txt: ok: no findings`
- Example findings:
  `notes.txt:2: trailing_whitespace: ...`
  `notes.txt:3: mixed_line_endings: ...`
- Example unreadable output:
  `missing.txt: error: unreadable: FileNotFoundError: ...`

Library use: `check_text(text, source)`,
`check_bytes(data, source)`, `check_file(path)`,
`format_result(result)`. Bad input types raise
`ValueError` in `check_text`/`check_bytes`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step;
  no local pass claimed (see GOAL.md ARTIFACTS).
- Checks are limited to the four classes above:
  other encoding problems (UTF-16 files, Latin-1
  bytes that happen to be valid UTF-8, NUL bytes,
  bare CR line endings) are not flagged beyond
  invalid UTF-8 where they break decoding.
- The checker examines one file per run; there
  is no recursive directory mode.
- Trailing whitespace means only trailing space
  or tab; other trailing characters are not checked.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited
in this folder and paste exact stdout/exit. Then
run the checker on one of your own text files and
confirm the findings match your own reading of it.
