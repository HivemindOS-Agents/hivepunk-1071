# plus-count-rows

opportunity: none

Counts `+` characters per row and prints each row count plus a total.

## Usage

Literal text:

```
python3 plus_count_rows.py "a+b++c"
```

File:

```
python3 plus_count_rows.py --file input.txt
```

Output example for two rows `a+b` and `++`:

```
1: 1
2: 2
total: 3
```

## Counting rules

- Rows are split on line boundaries (`str.splitlines()`).
- Every literal `+` character in a row is counted, including repeats.
- Row numbers start at 1. The last line is `total: N` where N is the sum of all rows.
- Empty input has no rows and a total of 0.
- Files are read as UTF-8 text.

## Self-test

```
python3 self_test.py
```

The self-test uses inline-string samples and a temporary file; there are no fixture files.

## Untested

- Not run by the author; the first run by the repository runner is the first evidence.
- Very large files, non-UTF-8 files, and files with unusual line endings are untested.
- Behaviour when both literal text and `--file` are given (the file wins) is implemented but not exercised by the self-test.
