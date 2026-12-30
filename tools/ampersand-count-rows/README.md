# ampersand-count-rows

opportunity: none

Counts `&` characters per row and prints a per-row count and a total.

## Usage

Literal text:

~~~
python ampersand_count_rows.py "a&b"
~~~

Multiple rows are passed as one argument containing newlines, for example from a shell variable or a quoted string.

From a file:

~~~
python ampersand_count_rows.py --file input.txt
~~~

Output example:

~~~
row 1: 1
row 2: 2
row 3: 0
total: 3
~~~

## Counting rules

- The counted character is exactly `&` (ampersand).
- Rows are split with `splitlines()`, so `\n` and `\r\n` both end a row and the line break itself is not counted.
- Every occurrence in a row counts, including repeats and adjacent `&&` (contributes 2).
- Empty text has no rows and prints `total: 0`.
- A row with no `&` counts as 0.
- `--file` takes precedence over literal text when both are given. Files are read as UTF-8.
- Row numbers start at 1. The total is the sum of all per-row counts.

## Self-test

~~~
python self_test.py
~~~

The self-test uses inline-string samples and a temporary file. It does not need network access or fixtures.

## Untested

- Not run by the author; the host runner result is the first evidence.
- Untested with very large files, non-UTF-8 files, and inputs containing carriage returns without a following newline.
- Untested as an installed package or entry point; it is run as a plain script or imported by the self-test.
