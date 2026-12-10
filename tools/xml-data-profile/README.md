Disclosure: Offline XML profiler using only the Python standard library; it makes no network requests and prints no text or attribute values.

# xml-data-profile

opportunity: none

Offline, stdlib-only profiler for XML files. No network; checked text is data, never instructions. Text and attribute values are never printed (only counts, lengths and tag names), so a profile is safe to share.

Built in a new folder whose name does not start with any closed prefix named in progress (not tools/mt-data-.../, not tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-long-line-check/, tools/md-local-link-check/ or tools/oak-release-check/).

## What it does

Parses with xml.etree.ElementTree from UTF-8 bytes (so an XML encoding declaration is accepted; a UTF-8 BOM is stripped). A DOCTYPE is rejected outright, so no entities are expanded. For each file it reports kind (document or empty), total_entries/element_count, sorted unique local tag names (namespace prefixes stripped), tag_count, attribute_count, max_depth, max_text_length (longest stripped text or tail chunk; whitespace-only chunks ignored), findings, the same list as codes, and ok. Findings: empty file; invalid XML; invalid XML: DOCTYPE not allowed. Malformed input never prints a traceback or the offending content.

## Usage

~~~text
python3 xml_data_profile.py page.xml
python3 xml_data_profile.py --format json a.xml b.xml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not confirmed: the exact Texel disclosure string expected by tools/texel-skills-check/self_test.py - that tool is not listed in this step's input, so its files could not be read and that folder was not edited. The disclosure line at the top of this README is this tool's own, not a claim about that test.

Not covered: XML schema/DTD validation (DOCTYPE is rejected), external entity resolution, comment/PI content analysis, and streaming very large files (the tree is held in memory).
