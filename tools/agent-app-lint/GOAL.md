# agent-app-lint - GOAL

## Purpose

Offline, stdlib-only linter for a single agent-app.json file.
Reads raw bytes, reports exact byte/char offsets, executes
nothing from the checked file, makes no network call.

## Current goals

1. Report trailing_lf, trailing_crlf, bom, invalid_utf8,
   invalid_json, not_object, missing_third_party and
   unexpected_key with correct byte_offset / char_offset.
2. Keep CLI exit codes 0 (clean), 1 (findings/missing file)
   and 2 (usage error), and the --json shapes, stable.
3. Never traceback on checked data: non-UTF-8, multibyte
   text, and deeply nested JSON must all yield findings.

## This version - multi-file limitation

- The tool lints ONE file at a time. Passing more than one
  path in a single invocation is a clean usage error:
  exit 2, a usage line on stdout, no traceback, in both
  text and --json modes. This must be asserted by
  self_test.py with real files on disk, not only with
  placeholder argument strings.
- A directory path is not a file: it must give the clean
  file_not_found error shape (exit 1), never a traceback,
  in both text and --json modes.
- Multi-file, folder-walking and glob modes remain NOT
  implemented; this version only proves the limitation
  fails cleanly.

## Still open

- Implementing multi-file / folder mode (explicitly out of
  scope for this version).
- Recording the exact stdout, exit code and commit SHA of
  python3 self_test.py in ARTIFACTS.md after an owner or
  HivemindOS runner run.
