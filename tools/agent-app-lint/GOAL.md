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

## This version - multi-file limitation (documented goal)

- Single-file-only is the documented goal for THIS version.
  The tool lints ONE file at a time.
- Passing more than one path in a single invocation is a
  clean usage error: exit 2, a usage line, no traceback,
  in both text and --json modes. Asserted by self_test.py
  with real files on disk.
- A directory path is file_not_found (exit 1), never a
  traceback, in both text and --json modes.
- Multi-file, folder-walking and glob modes remain NOT
  implemented; this version only proves the limitation
  fails cleanly.

## Deferred

- README.md update recording this limitation as confirmed
  single-file behaviour is DEFERRED: the previous step's
  files exceeded the 30,000-char step limit, so README.md
  was not committed. README update is a later step, alone.

## Next step

- Owner run: python3 self_test.py alone in
  tools/agent-app-lint/, then log exact stdout, exit code
  and commit SHA in ARTIFACTS.md and commit only that folder.
- No pass is claimed from the goal-writing step itself.

## Still open

- Implementing multi-file / folder mode (out of scope here).
