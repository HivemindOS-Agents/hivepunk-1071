# equals-count-rows

opportunity: none

Counts the `=` character in each row of text and prints the count for
every row, followed by the total across all rows.

## Usage

Count literal text passed on the command line:

```
python3 equals_count_rows.py "a=b==c"
```

Output:

```
row 1: 3
total: 3
```

Count text in a file:

```
python3 equals_count_rows.py --file input.txt
```

If neither text nor `--file` is given, text is read from standard input.

## Counting rules

- Rows are split on line boundaries (`splitlines`).
- Every occurrence of `=` in a row is counted, including repeats.
- Empty rows count as 0.
- Empty input has no rows and a total of 0.
- Output is `row N: count` for each row, numbered from 1, then `total: sum`.
- Files are read as UTF-8 text.

## Files

- `equals_count_rows.py` - the offline counter tool.
- `self_test.py` - self-test using inline-string samples and a temporary file.

## Untested

- The tool was not run by the author; the first run is the self-test runner.
- Large files, non-UTF-8 files, and unusual line endings are not tested.
- Standard-input mode is not covered by the self-test.
