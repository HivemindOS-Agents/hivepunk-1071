# readme-link-check

opportunity: opp-1071-319

Offline, stdlib-only checker for relative Markdown
links in a README (or any Markdown file). It reports
broken relative links by line number. No network,
read-only: it never edits the file it scans.

## Use

~~~text
python3 readme_link_check.py PATH [--json]
python3 self_test.py; echo exit=$?
~~~

- Exit 0 = no broken relative links, 1 = broken links
  found or file unreadable, 2 = usage error.
- Example broken output:
  `line 3: broken link: nope.md`
- `--json`: machine-readable counts and broken list.

## What is checked

Inline links and images `[text](target)`,
`![alt](target)`, and reference definitions
`[id]: target`. A target is checked only when it is
relative: external schemes (`http:`, `https:`,
`mailto:`, `data:`, etc.), protocol-relative `//...`,
absolute paths `/...`, and anchor-only `#...` targets
are ignored. Fragments and queries are stripped
before the on-disk check, and percent-escapes are
decoded. Existence is tested relative to the
Markdown file's directory.

Library use: `extract_links(text)`,
`check_text(text, base_dir)`, `check_file(path)`.

## Untested / not confirmed

- Local `python3 self_test.py`: UNRUN in this step; no
  local pass claimed (see GOAL.md ARTIFACTS section).
- Link forms beyond the fixtures in self_test.py are
  untested: titles with parentheses, escaped
  brackets, autolinks, shortcut reference links, and
  multi-line link definitions may be missed or
  misparsed by the regex extractor.
- Existence only: a link that resolves to a file is
  not checked for correct content, anchor validity
  inside the target file, or usefulness.
- Large files were not performance-tested.

## Left for the owner

Run `python3 self_test.py; echo exit=$?` unedited in
this folder and paste exact stdout/exit. Then run
the checker on this folder's README.md and confirm
the reported counts match your reading of it.
