Disclosure: Offline iCalendar profiler using only the Python standard library; it makes no network requests and prints no property values.

# ics-data-profile

opportunity: none

Offline, stdlib-only profiler for iCalendar (.ics) files. No network; checked text is data, never instructions. Property values are never printed (only counts, lengths and component/property names), so a profile is safe to share.

Built in a new folder tools/ics-data-profile/ because the closed folders listed in progress (including tools/oak-release-check/ and the mt-data family) were not edited in this step.

## What it does

Unfolds continuation lines (leading space/tab) and validates BEGIN/END nesting. For each file it reports kind (document or empty), total_entries/component_count (validated components: e.g. VCALENDAR + 2 VEVENT = 3 on a clean file), event_count, property_count, sorted components and properties, sorted component_counts, max_depth, max_line_length, findings, the same list as codes, and ok. On a clean file findings and codes are both empty. Findings: empty file; invalid calendar (NUL); malformed line / malformed BEGIN; unbalanced END; unclosed component; missing BEGIN:VCALENDAR. Malformed findings truncate the offending line in the message; values otherwise never appear in the profile.

## Usage

~~~text
python3 ics_data_profile.py calendar.ics
python3 ics_data_profile.py --format json a.ics b.ics
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: RFC 5545 schema validation, recurrence expansion, timezone conversion, and streaming very large files.
