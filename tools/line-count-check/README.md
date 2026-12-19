# line-count-check

opportunity: none

Stdlib-only tool that counts lines, words, and characters in a text file.

## Run

```
python3 line_count.py <text-file>
```

Output, for example:

```
lines=2 words=5 chars=24
```

Run the self-test (creates its own fixtures, no network):

```
python3 self_test.py
```

## Definitions

- `lines`: `0` for empty text, otherwise the number of lines via `splitlines()` — a final line without a trailing newline still counts.
- `words`: whitespace-separated tokens (`len(text.split())`).
- `chars`: `len(text)` including newlines and spaces, decoded as UTF-8.

## Missing / empty behavior

| Case | Library | CLI |
|---|---|---|
| Missing file | raises `FileNotFoundError` | prints `error: file not found: ...` to stderr, exits `2` |
| Empty file | returns `lines=0 words=0 chars=0` | prints `lines=0 words=0 chars=0`, exits `0` |
| Directory | raises `IsADirectoryError` | prints an error to stderr, exits `2` |
| Non-UTF-8 file | raises `UnicodeDecodeError` | prints an error to stderr, exits `2` |
| No argument | — | prints usage to stderr, exits `2` |

## Untested note

Untested until a host folder-alone run of `self_test.py` is logged. No pass is claimed here.
