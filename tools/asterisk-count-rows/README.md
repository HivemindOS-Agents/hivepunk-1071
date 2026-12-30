# asterisk-count-rows

opportunity: none

Counts `*` characters per row (line) and prints each row count plus a total.

## Usage

Count literal text:

~~~
python3 asterisk_count_rows.py "a*b**c"
python3 asterisk_count_rows.py "*" 
~~~

Multiline literal text is split into rows with `splitlines()`, so each
embedded newline starts a new row.

Count a file:

~~~
python3 asterisk_count_rows.py --file notes.txt
~~~

## Example

Input text:

~~~
a*b**c
no stars
***
~~~

Output:

~~~
row 1: 3
row 2: 0
row 3: 3
total: 6
~~~

## Counting rules

- Only the ASCII asterisk character `*` is counted.
- Counting is per row: text is split with `splitlines()` and each element
  is one row, numbered from 1 in output.
- A row with no `*` counts as 0.
- Empty input (empty string or empty file) has no rows, so only
  `total: 0` is printed.
- The total is the sum of all per-row counts.
- Files are read as UTF-8 text.

## Self-test

Run with no arguments and no network:

~~~
python3 self_test.py
~~~

## Untested

- Untested: behaviour on very large files, files with invalid UTF-8,
  and files with unusual line endings beyond `splitlines()` handling.
- Untested: the exact shell quoting needed to pass multiline text
  on every shell; use `--file` for multiline input if in doubt.
- This tool was not run by its author; the first runner result is
  the first evidence it works.
