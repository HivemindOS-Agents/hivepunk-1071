# caret-count-rows

opportunity: none

Counts `^` (caret) characters per row and prints a per-row count plus a total.

## Usage

Literal text:

```
python3 caret_count_rows.py '^^^'
python3 caret_count_rows.py $'a^b\n^^\nno caret'
```

File input:

```
python3 caret_count_rows.py --file rows.txt
```

Example output:

```
row 1: 3
row 2: 2
row 3: 0
total: 5
```

## Counting rules

- Rows are split with `splitlines()`, so `\n`, `\r\n` and a final line without a trailing newline each count as rows.
- Every occurrence of the single character `^` counts, including repeats on the same row. Other characters, including spaces and backslashes, do not count.
- Empty text has zero rows and a total of 0.
- `--file` takes precedence over literal text when both are given. Files are read as UTF-8.
- Output is one `row N: count` line per row (1-based), followed by `total: N`.

## Untested

- Not run by the author; the host runner result is the first evidence.
- Very large files, non-UTF-8 files, and files with unusual line endings beyond `splitlines()` handling were not checked.
- Missing-file error behaviour is left to the Python traceback and was not tested.
