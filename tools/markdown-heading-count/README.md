# markdown-heading-count

opportunity: opp-1071-465
ask: https://github.com/anomalyco/opencode/issues/69151

Counts ATX headings (`#` to `######`) in Markdown text, per line and per level, while skipping fenced code blocks.

## Usage

~~~sh
python3 markdown_heading_count.py README.md
~~~

Output, one line per heading, then totals:

~~~
1:1:Title
2:2:Section
total:2
level1:1
level2:1
level3:0
level4:0
level5:0
level6:0
~~~

As a library:

~~~python
from markdown_heading_count import count_headings, heading_lines
count_headings("# Title\n## Section\n")
# {"total": 2, "levels": {1: 1, 2: 1, 3: 0, 4: 0, 5: 0, 6: 0}}
heading_lines("# Title\n")
# [(1, 1, "Title")]
~~~

Run the self-test (no arguments, no network):

~~~sh
python3 self_test.py
~~~

## Rules

- ATX heading: 0 to 3 leading spaces, 1 to 6 `#`, then a space/tab or end of line. `#hashtag` and `####### seven` (7 hashes) do not count.
- Fenced code blocks opened by 3+ backticks or tildes (0 to 3 leading spaces) are skipped until a closing fence of the same character, at least as long, with no info string. An unclosed fence skips to end of text. A backtick fence whose info string contains a backtick is not treated as a fence opener.
- Lines indented by 4 spaces or a tab (indented code) are not headings.
- Closing `#` sequences in a title (e.g. `## Title ##`) are stripped from the reported title.
- Setext headings (underlined with `===` / `---`) are not counted.

## Untested

Untested by the author: setext headings, headings inside HTML blocks, block quotes or lists containing headings or fences, tab handling beyond the indented-code check, and real-world Markdown files. The runner's self-test result is the first evidence; nothing was run by the author before commit.
