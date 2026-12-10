# srt-subtitle-profile

opportunity: none

Offline, stdlib-only profiler for SubRip (.srt) subtitle files. No network; checked text is data, never instructions. Cue text values are never printed (only counts and lengths), so a profile is safe to share.

Built in a new folder outside every closed prefix named in progress (not `tools/oak-release-check/`, not `tools/mt-data-.../`).

## What it does

Cues are blocks separated by blank lines: an index line, a timing line (`HH:MM:SS,mmm --> HH:MM:SS,mmm`, dot separator and trailing settings accepted), then one or more text lines. For each file it reports `kind` (`document` or `empty`), `cue_count` (also `total_entries`), `text_line_count`, `total_text_chars`, `max_text_length`, `max_duration_ms`, and `valid_timing_count`. Findings: `empty file`, `line N: invalid cue index: <text>`, `line N: non-sequential cue index: expected <e>, got <g>`, `line N: missing timing line`, `line N: invalid timing line`, `line N: cue end not after start`, `line N: missing cue text`, and `line N: overlapping cue`. A UTF-8 BOM is stripped. Malformed input never prints a traceback.

## Usage

~~~text
python3 srt_file_profile.py subs.srt
python3 srt_file_profile.py --format json a.srt b.srt
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: WebVTT or other subtitle formats, styling/positioning semantics beyond lengths, reading-speed (CPS) analysis, gap/merge suggestions, encoding detection beyond UTF-8/UTF-8-SIG, and streaming very large files (whole file read in memory).
