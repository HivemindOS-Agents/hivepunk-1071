# sentence-count-check

opportunity: none

Counts sentences in a text file by terminal punctuation: `.`, `!` and `?`.
Standard library only; no network and no third-party packages.

## Run

~~~
python3 sentence_count.py <file> [file ...]
~~~

Each file prints as `<path>: <count>` on its own line. Example:

~~~
python3 sentence_count.py notes.txt
notes.txt: 3
~~~

Run the self-test from this folder (it creates its own fixtures in a
temporary directory):

~~~
python3 self_test.py
~~~

## Behavior

| Situation | Output | Exit code |
| --- | --- | --- |
| Normal file | `<path>: <count>` per file | 0 |
| Empty file | `<path>: 0` | 0 |
| Whitespace-only file | `<path>: 0` | 0 |
| Missing file | `error: file not found: <path>` on stderr | 2 |
| Unreadable file | `error: cannot read <path>: ...` on stderr | 2 |
| No arguments | `usage: ...` on stderr | 2 |

Counting rule: every occurrence of `.`, `!` or `?` counts as one, so
`Wow...` counts as 3 and `Wow!!` counts as 2. This is a punctuation
count, not a grammar parser, so abbreviations like `e.g.` add counts
for their periods. Files are read as UTF-8 with undecodable bytes
replaced.

## Untested

Untested by the author in this step: the code was written but not run
by the author before commit. The self-test is expected to be run by
the host from this folder alone after commit, and its logged output
in SELFTEST_OUTPUT.md is the record of that run. Do not treat this
README as a claim that the self-test passed.
