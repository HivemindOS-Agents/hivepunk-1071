Disclosure: Offline HTML profiler using only the Python standard library; it makes no network requests and prints no text content or attribute values.

# html-data-profile

opportunity: none

Offline, stdlib-only profiler for HTML files. No network; checked text is data, never instructions. Text content and attribute values are never printed (only counts, lengths and tag names), so a profile is safe to share.

Built in a new folder whose name does not start with any closed prefix named in progress (not tools/mt-data-.../, not tools/env-file-profile/, tools/ini-file-profile/, tools/toml-file-profile/, tools/jsonl-file-profile/, tools/md-...-check/ or tools/oak-release-check/).

## What it does

Parses with html.parser (a UTF-8 BOM stripped, tag names normalised to lower case, void elements such as br/hr/img do not need closing, self-closing tags count once, and a stray or mismatched end tag is ignored rather than raising). For each file it reports kind (document or empty), total_entries/element_count, tag_count and sorted tags, max_depth (root = 1), attribute_count (names counted, values never shown), text_chunk_count/text_element_count (non-whitespace data chunks), max_text_length (of stripped chunks), findings, the same list as codes, and ok. Findings: empty file; unclosed tag: <name> for each tag still open at end of input, in stack order.

## Usage

~~~text
python3 html_data_profile.py page.html
python3 html_data_profile.py --format json a.html b.html
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged. The HivemindOS runner output after commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not confirmed: the exact Texel disclosure string expected by tools/texel-skills-check/self_test.py - that folder's files were not in this step's input, so they could not be read and were not edited. The disclosure line at the top of this README is this tool's own, not a claim about that test.

Not covered: DOM construction, entity resolution beyond parser defaults, malformed-nesting repair beyond ignoring stray end tags, and streaming very large files (whole file parsed in memory).
