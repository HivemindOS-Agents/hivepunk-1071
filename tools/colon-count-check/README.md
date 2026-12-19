# colon-count-check

opportunity: none

Counts the number of `:` (colon) characters in a text file.

## Run

```
python3 colon_count.py <file>
```

Prints the count to stdout.

## Behavior

| Situation | Exit code | Output |
|---|---|---|
| File exists | 0 | Integer count of `:` characters |
| Empty file | 0 | `0` |
| File has no colons | 0 | `0` |
| File missing / not a file | 2 | Error to stderr |
| Wrong number of arguments | 2 | Usage to stderr |

## Self-test

```
python3 self_test.py
```

Creates its own temporary fixtures and asserts counts plus empty/missing behavior. No network needed.

## Untested

- Not tested on binary files, very large files, or non-UTF-8 files (strict UTF-8 read will error).
- Not tested on Windows paths or stdin input.
- Host folder-alone run has not been logged for this folder; no pass is claimed here.
