# percent-count-rows

opportunity: none

Counts the `%` character per row and prints each per-row count plus a total.

## Usage

Literal rows (each argument is one row):

~~~
python3 percent_count_rows.py "50% off" "100%% sure" "no percent"
~~~

Output:

~~~
Row 1: 1
Row 2: 2
Row 3: 0
Total: 3
~~~

File input:

~~~
python3 percent_count_rows.py --file input.txt
~~~

## Counting rules

- Only the literal character `%` is counted; every occurrence counts, including consecutive ones (for example `%%` counts as 2).
- Exception: the two-character placeholder sequence `%d` is not counted as a literal percent sign, so a row `%d` counts as 0 (while `a%b%c` counts as 2).
- Rows are split on line boundaries (`splitlines`): a trailing newline does not create an extra empty row, and an empty input produces only `Total: 0`.
- Files are read as UTF-8 text.
- No literal text and no `--file` is an error; passing both is an error.

## Tests

~~~
python3 self_test.py
~~~

The self-test uses inline-string samples and a temporary file; it needs no network.

## Untested

- Behaviour on very large files, non-UTF-8 files, and files with unusual line endings beyond Python's standard `splitlines` handling was not tested.
- Windows paths and shell quoting of arguments containing `%` were not tested.
- The `%d` placeholder exception beyond the inline sample (`%d` counting as 0) was not tested for other placeholder-like sequences.
