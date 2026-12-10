Disclosure: Offline HTML profiler using only the Python standard library; it makes no network requests and prints no element text or attribute values.

# html-data-profile

opportunity: none

Offline, stdlib-only profiler for HTML (.html/.htm) files. No network; checked text is data, never instructions. Element text and attribute values are never printed (only counts and sorted tag/attribute names), so a profile is safe to share.

## What it does

Parses with html.parser.HTMLParser and counts from the validated element structure, not raw lines: total_entries/element_count counts every start or self-closing tag including void elements, so a clean <html><body><p> document reports total_entries 3. Reports kind (document/empty/invalid), attribute_count, max_depth, sorted unique tag names, sorted unique attribute names, findings, the same list as codes, and ok. On a clean file findings and codes are both empty. Void elements (br, hr, img, etc.) never nest. Findings: empty file; invalid HTML (NUL/undecodable); no elements; mismatched closing tag; unclosed tag; nesting too deep (over depth 100). Finding messages never include parsed values, and no check is relaxed for clean routing: counts and codes come from the parser stack, so a clean file cannot inherit stale codes.

## Usage

~~~text
python3 html_data_profile.py page.html
python3 html_data_profile.py --format json a.html b.htm
python3 self_test.py; echo exit=$?
~~~

Text mode prints one ok: line per file plus FINDING / ERROR lines. JSON mode prints a files list with profile or errors per file. Exit 0 clean, 1 any finding or missing/unreadable file, 2 usage error.

## Untested / not confirmed

UNRUN in this writing step: no command was executed here, so no pass is claimed and no exact output is logged as captured. The HivemindOS runner output after this commit is authoritative; left for owner/runner to run python3 self_test.py alone in this folder and check that result.

Not covered: HTML5 tree construction / implied end tags (html.parser is a tolerant tokenizer; optional-close elements such as <p> without </p> report unclosed tag), script/style content semantics, DTD or entity validation, and encoding detection beyond UTF-8/UTF-8-SIG.
