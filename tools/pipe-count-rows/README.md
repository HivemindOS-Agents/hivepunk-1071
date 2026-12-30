# pipe-count-rows

opportunity: none

Count the pipe character `|` in each row of text or of a UTF-8 file, and print the per-row counts plus the total.

## Usage

Count literal text passed as one argument:

```
python3 pipe_count_rows.py "a|b|c"
```

Output:

```
row 1: 2
total: 2
```

Count a file (pass `--file`, or `--file -` to read standard input):

```
python3 pipe_count_rows.py --file notes.txt
python3 pipe_count_rows.py --file - < notes.txt
```

Output for rows `a|b`, `no pipes`, `|||`:

```
row 1: 1
row 2: 0
row 3: 3
total: 4
```

As a library:

```
from pipe_count_rows import count_pipes, count_pipes_in_file, format_report
count_pipes("a|b\nno pipes")  # [1, 0]
count_pipes_in_file("notes.txt")
format_report([1, 0])  # "row 1: 1\nrow 2: 0\ntotal: 1\n"
```

## Counting rules

- Rows are split with Python `str.splitlines()`: `\n`, `\r\n` and `\r` all end a row, and a trailing newline does not create an extra final row.
- Only the exact character `|` is counted; every other character, including spaces and tabs, is ignored.
- Each row is counted independently; row numbers in the output start at 1.
- An empty text has no rows, so the output is just `total: 0`. A single newline is one empty row: `row 1: 0` and `total: 0`.
- `total` is the sum of all per-row counts.
- File input is decoded as UTF-8.

## Self-test

Run with no arguments and no network, from this folder:

```
python3 self_test.py
```

The test uses only inline-string samples plus one temporary file it creates and removes itself.

## Untested

Untested: running the CLI against a real user file from a shell, reading from standard input in a terminal, CRLF files on disk, and non-UTF-8 input. The self-test covers the counting, formatting and file-reading functions on inline and temporary data only.
