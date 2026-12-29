import argparse
import re
import sys
from pathlib import Path

_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*)|[ \t]*)$")
_FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def _strip_title(raw):
    title = raw.strip()
    title = re.sub(r"[ \t]+#+[ \t]*$", "", title)
    return title.strip()


def heading_lines(text):
    lines = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for lineno, line in enumerate(text.splitlines(), start=1):
        fence_match = _FENCE_RE.match(line)
        if in_fence:
            if fence_match is not None:
                marker = fence_match.group(1)
                rest = fence_match.group(2)
                if (
                    marker[0] == fence_char
                    and len(marker) >= fence_len
                    and rest.strip() == ""
                ):
                    in_fence = False
                    fence_char = ""
                    fence_len = 0
            continue
        if fence_match is not None:
            marker = fence_match.group(1)
            rest = fence_match.group(2)
            if marker[0] == "`" and "`" in rest:
                pass
            else:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
                continue
        if line.startswith("    ") or line.startswith("\t"):
            continue
        match = _HEADING_RE.match(line)
        if match is None:
            continue
        level = len(match.group(1))
        raw = match.group(2)
        if raw is None:
            raw = ""
        lines.append((lineno, level, _strip_title(raw)))
    return lines


def count_headings(text):
    levels = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}
    found = heading_lines(text)
    for _lineno, level, _title in found:
        levels[level] += 1
    return {"total": len(found), "levels": levels}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count ATX Markdown headings, skipping fenced code blocks.")
    parser.add_argument("file", help="Markdown file to read (UTF-8)")
    args = parser.parse_args(argv)
    text = Path(args.file).read_text(encoding="utf-8")
    for lineno, level, title in heading_lines(text):
        sys.stdout.write(str(lineno) + ":" + str(level) + ":" + title + "\n")
    summary = count_headings(text)
    sys.stdout.write("total:" + str(summary["total"]) + "\n")
    for level in range(1, 7):
        sys.stdout.write("level" + str(level) + ":" + str(summary["levels"][level]) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
