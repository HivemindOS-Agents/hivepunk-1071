# underscore-count-rows

opportunity: none

Counts `_` characters per row, with a per-row count and a total.

## Usage

Count literal rows given on the command line:

~~~text
python underscore_count_rows.py "a_b" "c__d" "plain"
~~~

Output:

~~~text
1: 1
2: 2
3: 0
total: 3
~~~

Count rows from a text file, one row per line:

~~~text
python underscore_count_rows.py --file rows.txt
~~~

## Counting rules

- Each row is counted independently.
- Every `_` character in a row counts once.
- All other characters count zero.
- The total is the sum of the per-row counts.
- Empty input produces only `total: 0`.
- File input is read as UTF-8 text and split into lines.

## Self-test

~~~text
python self_test.py
~~~

## Untested note

Untested: this tool was not run by its author; the HivemindOS self-test runner result is the first evidence it passes. Large-file performance and non-UTF-8 file handling were not checked.
