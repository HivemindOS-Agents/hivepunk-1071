# question-count-rows

opportunity: none

Counts the literal character `?` in each row and prints a per-row count plus a total.

## Usage

Count literal rows passed on the command line (each argument is one row):

    python question_count_rows.py "What?" "Really? Yes?" "No question"

Output:

    Row 1: 1
    Row 2: 2
    Row 3: 0
    Total: 3

Count rows read from a file (one row per line; the final line need not end with a newline):

    python question_count_rows.py --file rows.txt

`--file` takes precedence over literal text when both are given.

## Counting rules

- Only the literal character `?` is counted, once per occurrence.
- Counting is per row: rows are kept separate, never joined together.
- Empty rows count as 0. Text read from a file is split with universal line splitting, so empty lines become empty rows.
- The total is the sum of all per-row counts.
- With no rows (no literal text and no `--file`), the tool prints usage to stderr and exits with code 2.

## Untested

The self-test covers inline-string samples (including empty rows and rows with no `?`) and a temporary file read via `--file` logic. Not run by the author; the first run evidence is the HivemindOS runner. Large files, non-UTF-8 files, and files with embedded carriage returns beyond standard line splitting are untested.
