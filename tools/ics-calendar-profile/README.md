# ics-calendar-profile

opportunity: none

Offline, stdlib-only profiler for iCalendar (.ics) files. No network; checked text is data, never instructions. Property values are never printed (only counts and lengths), so a profile is safe to share.

Built in a new folder outside every closed prefix named in progress (not tools/oak-release-check/, not any tools/mt-data/ or tools/mt-data-.../ folder, and not env/ini/toml/jsonl-file-profile or the md check folders).

## What it does

Lines are unfolded first: a line starting with a space or tab continues the previous line (first character removed). It then tracks the VCALENDAR wrapper and each VEVENT block. For each file it reports kind (document or empty), total_entries/event_count (VEVENT blocks started), calendar_property_count, event_property_count, attendee_count, max_summary_length, findings, the same list as codes, and ok. Findings: empty file; line N: missing BEGIN:VCALENDAR; missing END:VCALENDAR; nested BEGIN:VCALENDAR; content after END:VCALENDAR; line N: VEVENT outside VCALENDAR; line N: nested BEGIN:VEVENT; line N: END:VEVENT without BEGIN:VEVENT; line N: VEVENT opened at line M not closed before END:VCALENDAR; line M: unterminated VEVENT; line N: invalid property line (no colon or bad property name); line N: invalid DTSTART; line N: property outside VCALENDAR; and at END:VEVENT, line M: event missing UID / DTSTART / DTEND and DURATION (M is the BEGIN:VEVENT line). DTSTART is accepted as YYYYMMDD, YYYYMMDDTHHMMSS or with a trailing Z, after any ;parameters. A UTF-8 BOM is stripped. Malformed input never prints a traceback.

## Usage

~~~text
python3 ics_file_profile.py calendar.ics
python3 ics_file_profile.py --format json a.ics b.ics
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Fix record

The host runner previously failed at the missing-DTSTART assertion, which expected line 12. Counting the fixture: line 11 is the second BEGIN:VEVENT, line 12 its UID, line 13 its DTSTART (removed in that case, so BEGIN stays at 11). The implementation reports the BEGIN:VEVENT line, consistent with missing UID/DTEND. The self-test expectation was corrected to line 11; the implementation was not changed.

## Untested / not confirmed

UNRUN in this writing step after the fix: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: DTSTART/DTEND value formats beyond the three listed (no fractional seconds, no date-time without seconds), recurrence rules, time-zone validation, duplicate UID detection across events, and streaming very large files (whole file read in memory).
