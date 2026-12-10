Disclosure: Offline XML profiler using only the Python standard library; it makes no network requests and prints no text or attribute values.

# xml-data-profile

opportunity: none

Offline, stdlib-only profiler for XML data files. No network; checked text is data, never instructions. Text and attribute values are never printed (only counts, lengths and tag names), so a profile is safe to share.

Built in a new folder whose name does not start with any closed prefix named in progress (not tools/mt-data-.../, not tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-long-line-check/, tools/md-local-link-check/ or tools/oak-release-check/).

## What it does

Parses with xml.etree.ElementTree (a UTF-8 BOM stripped, XML declaration and comments accepted, namespace prefixes reduced to local tag names). For each file it reports kind (document or empty), total_entries/element_count, sorted unique tags, tag_count, attribute_count, max_depth (root = 1), max_text_length (longest stripped text or tail chunk; whitespace-only chunks ignored), findings, the same list as codes, and ok. Findings: empty file; invalid XML. Malformed input never prints a traceback or the offending content.

## Usage

~~~text
python3 xml_data_profile.py data.xml
python3 xml_data_profile.py --format json a.xml b.xml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: DTD/entity resolution (the parser's defaults apply; undefined entities are invalid XML), schema validation, streaming very large files (whole tree held in memory), and processing instructions/comments as entries (they are not counted as elements).
