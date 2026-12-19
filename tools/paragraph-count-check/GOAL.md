# Goal

Ship `paragraph-count-check`: a stdlib-only tool that counts non-empty paragraphs separated by blank lines, with missing-file exit 2 and empty-file count 0, verified by a folder-alone self-test.

## Tasks

1. Implement `paragraph_count.py` with `count_paragraphs(text)` and a CLI printing the count.
2. Implement `self_test.py` at folder top, creating its own fixtures and asserting counts, empty-file zero, and missing-file exit 2.
3. Document run command, behavior table, and untested areas in `README.md`.
4. Leave pass claim and any publishing to a logged folder-alone host run by the owner.
