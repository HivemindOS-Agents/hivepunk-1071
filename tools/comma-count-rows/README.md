# comma-count-rows

opportunity: none

Counts the `,` character in each row of text and prints a per-row count plus a total.

## Usage

Literal text (quote text containing newlines so the shell passes it as one argument):

    python3 comma_count_rows.py "a,b,c"
    python3 comma_count_rows.py "a,b
no commas
,,"

From a file:

    python3 comma_count_rows.py --file input.txt

## Example output

For the text `a,b,c` followed by a row with no commas and a row `,,`:

    Row 1: 2
    Row 2: 0
    Row 3: 2
    Total: 4

## Counting rules

- Rows are the lines of the input, split with Python `splitlines()`, numbered from 1.
- Each row's count is the number of literal `,` characters in that line (`line.count(",")`).
- `Total` is the sum of all per-row counts.
- Empty input has no rows and prints only `Total: 0`.
- A trailing newline does not create an extra row (standard `splitlines()` behaviour).
- With `--file`, the file is read as UTF-8 text; `--file` takes precedence over literal text if both are given.
- With neither literal text nor `--file`, the tool exits with an argument error.

## Untested

- Behaviour on very large files and on non-UTF-8 files is untested.
- Behaviour when the file path does not exist is untested beyond the normal Python error.
- Windows line endings and embedded carriage returns are untested beyond `splitlines()` handling.
- The self-test covers inline-string counting, empty input, formatting, `--file` via a temporary file, and argument parsing defaults; it is run by the host runner, not by the author.
