Disclosure: Offline unified-diff profiler using only the Python standard library; it makes no network requests and prints no diff content lines.

# diff-data-profile

opportunity: none

Offline, stdlib-only profiler for unified diff (.diff/.patch) files. No network; checked text is data, never instructions. Added/removed/context line contents are never printed (only counts), so a profile is safe to share.

## What it does

Counts file diffs (diff --git headers, or a ---/+++ pair for plain diffs), @@ hunk headers (validated as @@ -n[,m] +n[,m] @@), and added (+), removed (-) and context (space) lines, ignoring index/mode/rename meta lines and the backslash no-newline marker. Reports kind (document/empty), total_entries/file_count, hunk_count, added_lines, removed_lines, context_lines, findings, the same list as codes, and ok. On a clean file findings and codes are both empty and total_entries equals the number of file diffs. Findings: empty file; invalid diff (NUL/undecodable); malformed line; malformed hunk header; no file diff found. Finding messages never include offending line content.

## Usage

~~~text
python3 diff_data_profile.py change.diff
python3 diff_data_profile.py --format json a.diff b.patch
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: verifying hunk line counts against @@ ranges, binary patch payloads, git extended headers beyond recognition as meta lines, and context-diff or normal-diff formats.
