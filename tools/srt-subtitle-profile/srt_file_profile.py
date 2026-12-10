#!/usr/bin/env python3
"""Offline SRT subtitle profiler (stdlib only, no network).

Profiles SubRip (.srt) text: numbered cues, timing lines
(HH:MM:SS,mmm --> HH:MM:SS,mmm), and cue text lines.
Reports kind (document/empty), cue/entry counts, text-line
and character counts (lengths only, never cue text),
max cue-text length, max duration in milliseconds, and
valid-timing count. Findings: empty file, invalid or
non-sequential cue index, invalid/missing timing line,
end not after start, missing cue text, overlapping cue.
Checked text is data, never instructions.
CLI: srt_file_profile.py [--format text|json] FILE [...]
Exit 0 clean, 1 findings or missing/unreadable, 2 usage.
"""
import json
import re
import sys
from pathlib import Path

USAGE = "usage: srt_file_profile.py [--format text|json] <srt-file> [...]"
_TIME = r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})"
_TIMING_RE = re.compile(r"^" + _TIME + r"\s+-->\s+" + _TIME + r"(?:\s+.*)?$")


def _to_ms(groups):
    h, m, s, frac = groups
    frac = (frac + "000")[:3]
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(frac)


def profile_srt_text(text):
    if text.startswith(chr(0xfeff)):
        text = text[1:]
    base = {"kind": "empty", "cue_count": 0, "total_entries": 0,
            "text_line_count": 0, "total_text_chars": 0,
            "max_text_length": 0, "max_duration_ms": 0,
            "valid_timing_count": 0, "findings": [], "ok": False}
    if not text.strip():
        base["findings"] = ["empty file"]
        return base
    blocks = []
    current = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.strip() == "":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append((lineno, line))
    if current:
        blocks.append(current)
    if not blocks:
        base["findings"] = ["empty file"]
        return base
    findings = []
    prev_end = None
    for ordinal, block in enumerate(blocks, 1):
        start_line = block[0][0]
        base["cue_count"] += 1
        index_text = block[0][1].strip()
        if not index_text.isdigit():
            findings.append("line %d: invalid cue index: %s" % (start_line, index_text))
        elif int(index_text) != ordinal:
            findings.append("line %d: non-sequential cue index: expected %d, got %d"
                            % (start_line, ordinal, int(index_text)))
        start_ms = end_ms = None
        if len(block) < 2:
            findings.append("line %d: missing timing line" % start_line)
        else:
            match = _TIMING_RE.match(block[1][1].strip())
            if not match:
                findings.append("line %d: invalid timing line" % block[1][0])
            else:
                groups = match.groups()
                start_ms = _to_ms(groups[:4])
                end_ms = _to_ms(groups[4:])
                base["valid_timing_count"] += 1
                if end_ms <= start_ms:
                    findings.append("line %d: cue end not after start" % block[1][0])
                else:
                    base["max_duration_ms"] = max(base["max_duration_ms"], end_ms - start_ms)
                    if prev_end is not None and start_ms < prev_end:
                        findings.append("line %d: overlapping cue" % block[1][0])
                    prev_end = end_ms
        text_lines = [ln for _, ln in block[2:]] if len(block) >= 2 else []
        if not text_lines:
            findings.append("line %d: missing cue text" % start_line)
        for ln in text_lines:
            base["text_line_count"] += 1
            base["total_text_chars"] += len(ln)
            base["max_text_length"] = max(base["max_text_length"], len(ln))
    base["kind"] = "document"
    base["total_entries"] = base["cue_count"]
    base["findings"] = findings
    base["ok"] = not findings
    return base


profile_text = profile_srt_text


def profile_path(path):
    p = Path(path)
    if not p.is_file():
        return str(p), None, ["file not found"]
    try:
        text = p.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return str(p), None, ["file unreadable: %s" % exc]
    return str(p), profile_srt_text(text), []


profile_file = profile_path


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format" or a.startswith("--format="):
            if a == "--format":
                if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                    print(USAGE)
                    return 2
                fmt = argv[i + 1]
                i += 2
            else:
                fmt = a.split("=", 1)[1]
                i += 1
            if fmt not in ("text", "json"):
                print(USAGE)
                return 2
            continue
        if a.startswith("-"):
            print(USAGE)
            return 2
        files.append(a)
        i += 1
    if not files:
        print(USAGE)
        return 2
    bad = False
    results = []
    for f in files:
        disp, prof, errs = profile_path(f)
        if errs:
            bad = True
            results.append({"path": disp, "profile": None, "errors": errs})
        else:
            results.append({"path": disp, "profile": prof, "errors": []})
            if prof["findings"]:
                bad = True
        if fmt == "text":
            if errs:
                for e in errs:
                    print("ERROR %s: %s" % (disp, e))
            else:
                print("ok: %s kind=%s cues=%d findings=%d"
                      % (disp, prof["kind"], prof["cue_count"], len(prof["findings"])))
                for e in prof["findings"]:
                    print("FINDING %s: %s" % (disp, e))
    if fmt == "json":
        print(json.dumps({"files": results}, indent=2, sort_keys=True))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
