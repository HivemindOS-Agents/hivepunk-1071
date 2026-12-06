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

## This version - deep nesting

- Deeply nested JSON (200-level arrays/objects, valid and
  truncated) must lint without RecursionError or traceback
  and with correct findings.
- A nesting depth beyond the interpreter recursion limit
  must be a clean invalid_json finding, not a crash.

## Still open

- Multi-file / folder mode (not implemented).
- Recording the exact stdout, exit code and commit SHA of
  python3 self_test.py in ARTIFACTS.md after an owner or
  HivemindOS runner run.
