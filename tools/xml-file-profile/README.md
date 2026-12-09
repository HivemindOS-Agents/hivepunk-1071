# xml-file-profile

opportunity: none

Offline, stdlib-only profiler for XML files. No network; checked text is data, never instructions. Element text and attribute values are never printed (only tag local names, which identify structure, and counts), so a profile is safe to share. Built in a new folder because the folders named in progress as closed (tools/toml-file-profile/, tools/jsonl-file-profile/, tools/mt-data/ and every tools/mt-data-.../, tools/md-long-line-check/, tools/md-local-link-check/, tools/oak-release-check/) are not used for this work.

## What it does

For each file it reports `kind` (`document`, or `empty`/`invalid`), root key (`keys` has the root local name), `total_entries`/`element_count`, `tag_counts` keyed by local name with namespaces stripped and sorted, `attribute_count` (namespace declarations are not attributes), `leaf_count` (elements with no child elements), `text_node_count` (elements whose direct text is non-whitespace after stripping), `max_depth` (root = 1, each nested element adds one), and `max_text_length` (longest stripped direct text, in characters). Findings: `empty file` (empty/whitespace-only text) and `invalid xml: parse error (line L column C)` or `invalid xml: <parser message>` for malformed input, including mismatched/unclosed tags and multiple roots. Empty elements and whitespace-only text are counted as such, not findings. A UTF-8 BOM and an XML encoding declaration are handled (parsing is done on UTF-8 bytes). Malformed input never prints a traceback.

## Usage

~~~text
python3 xml_profile.py data.xml
python3 xml_profile.py --format json a.xml b.xml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one `ok:` line per file (always the word ok, even when findings follow) plus FINDING / ERROR lines. JSON mode prints {"files":[{"path":...,"profile":{...}|null,"errors":[...]}]}. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed. The HivemindOS runner output after commit is authoritative; left for owner/runner to run `python3 self_test.py` alone in this folder and check that result.

Not covered: DTD/schema validation, external entities or XInclude resolution (elements from includes are not expanded), comments and processing instructions (not counted as elements), tail text after a child element (not counted as a text node), CDATA distinction (treated as ordinary text), non-UTF-8 encodings (files are read as UTF-8/UTF-8-SIG), and streaming very large files (the whole file is parsed in memory).
