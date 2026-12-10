Disclosure: Offline XML profiler using only the Python standard library; it makes no network requests and prints no element text or attribute values.

# xml-data-profile

opportunity: none

Offline, stdlib-only profiler for XML (.xml) files. No network; checked text is data, never instructions. Element text and attribute values are never printed (only counts and sorted element/attribute names), so a profile is safe to share.

## What it does

Parses with xml.etree.ElementTree after rejecting any DOCTYPE, so entities are never expanded. Reports kind (document/empty/invalid), total_entries/element_count (every element, including the root: a clean root with two children reports 3), attribute_count, max_depth, sorted unique element names, sorted unique attribute names (namespace prefixes stripped to local names), findings, the same list as codes, and ok. On a clean file findings and codes are both empty. Findings: empty file; invalid XML (parse error, duplicate attribute, multiple roots, NUL/undecodable); doctype not allowed; nesting too deep (over depth 100). Finding messages never include parsed values.

## Usage

~~~text
python3 xml_data_profile.py data.xml
python3 xml_data_profile.py --format json a.xml b.xml
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints a files list with profile or errors per file. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: DTD validation or schema validation, XInclude processing, processing-instruction counts, and comments (the default parser skips them, so they are not counted).
