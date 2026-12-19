# paragraph-count-check

opportunity: none

Counts non-empty paragraphs in a text file. A paragraph is a block of one or more consecutive non-blank lines; blank lines (empty or whitespace-only) separate paragraphs.

## Run

~~~sh
python paragraph_count.py <file>
~~~

Prints the count as a single integer to stdout.

## Behavior

| Input | Exit code | Output |
|---|---|---|
| File with paragraphs | 0 | Paragraph count |
| Empty file (0 bytes) | 0 | 0 |
| File with only blank lines | 0 | 0 |
| Missing file | 2 | Error message on stderr, no count |
| No argument / too many arguments | 2 | Usage on stderr |

Examples: `"a\n\nb"` counts as 2; `"\n\nhello\n\n"` counts as 1; `""` counts as 0.

## Self-test

~~~sh
python self_test.py
~~~

The self-test creates its own fixtures in a temporary directory, asserts counts plus empty-file and missing-file behavior, and exits 0 only when every check passes.

## Untested

Untested: behavior on non-UTF-8 files (read as UTF-8, may raise), very large files (whole file read into memory), and files with unusual line endings beyond Python's splitlines handling. No host folder-alone run result is claimed here.
