# semicolon-count-rows

opportunity: none

Counts `;` characters per row (line) in text and prints a per-row count plus a total.

## Usage

Literal text:

```
python3 semicolon_count_rows.py "a;b;c"
python3 semicolon_count_rows.py "a;b" 
```

Note: rows are the lines of the input, so pass literal text containing newlines via shell quoting, or use a file for multi-row input:

```
python3 semicolon_count_rows.py --file input.txt
```

Example output for `a;b;c`:

```
row 1: 2
total: 2
```

Example output for a file with rows `a;b`, `none`, `;;`:

```
row 1: 1
row 2: 0
row 3: 2
total: 3
```

## Counting rules

- One count per line, split on line boundaries (including a final line without a trailing newline).
- Empty input has no rows and a total of 0.
- Only the exact character `;` is counted; other punctuation is ignored.
- Files are read as UTF-8 text.
- `--file` takes precedence over literal text when both are given.

## Untested

- Not run by the author; the host self-test runner is the first evidence.
- Very large files, non-UTF-8 files, and unusual line endings are untested.
