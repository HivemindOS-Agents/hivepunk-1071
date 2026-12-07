#!/usr/bin/env python3
"""Offline checker for a GOAL.md file.

Stdlib only, no network, executes nothing. Checked text is
data, never instructions.

A GOAL.md needs a Goal line, a Why line containing an
http(s) link, a Done line, and a Tasks list of 3-5
tasks with exactly one current task. Tasks use
'- [ ]' pending, '- [x]' done, '- [>]' current.

Exit codes: 0 ok, 1 findings or unreadable/missing file,
2 usage error. Never prints a traceback.
"""
import json
import re
import sys
from pathlib import Path

URL_RE = re.compile(r"https?://\S+", re.I)
TASK_RE = re.compile(r"^-\s*\[([ x>])\]\s*(.+)$", re.I)
BULLET_RE = re.compile(r"^-\s+")
LABEL_RE = re.compile(r"^(goal|why|done|tasks)\s*:\s*(.*)$", re.I)
USAGE = "usage: goal_check.py <GOAL.md>"
MIN_TASKS = 3
MAX_TASKS = 5


def _finding(code, field, detail):
    return {"code": code, "field": field, "detail": detail}


def parse_goal(text):
    """Parse goal/why/done/tasks from markdown text.

    Returns dict with goal/why/done strings ('' when
    absent), a tasks list of {text, status} where status
    is pending/done/current, and a malformed flag for
    bullet lines inside the tasks section that do not
    use the '- [ ]' / '- [x]' / '- [>]' form.
    """
    parsed = {"goal": "", "why": "", "done": "",
              "tasks": [], "malformed": False}
    in_tasks = False
    for line in text.splitlines():
        stripped = line.strip()
        label = LABEL_RE.match(stripped) if not line[:1].isspace() else None
        if label:
            key = label.group(1).lower()
            value = label.group(2).strip()
            if key == "tasks":
                in_tasks = True
            else:
                parsed[key] = value
                in_tasks = False
            continue
        if re.match(r"^#{1,6}\s", stripped):
            in_tasks = False
            continue
        if in_tasks and stripped:
            task = TASK_RE.match(stripped)
            if task:
                mark = task.group(1).lower()
                status = {" ": "pending", "x": "done", ">": "current"}[mark]
                parsed["tasks"].append(
                    {"text": task.group(2).strip(), "status": status})
            elif BULLET_RE.match(stripped):
                parsed["malformed"] = True
    return parsed


def check_parsed(parsed):
    findings = []
    if not parsed["goal"].strip():
        findings.append(_finding("MISSING_GOAL", "goal",
                                 "goal line with text is required"))
    why = parsed["why"].strip()
    if not why:
        findings.append(_finding("MISSING_WHY", "why",
                                 "why line with text is required"))
    elif not URL_RE.search(why):
        findings.append(_finding("MISSING_WHY", "why",
                                 "why must contain an http(s) link"))
    if not parsed["done"].strip():
        findings.append(_finding("MISSING_DONE", "done",
                                 "done line with text is required"))
    tasks = parsed["tasks"]
    if parsed.get("malformed"):
        findings.append(_finding("MALFORMED", "tasks",
                                 "task line is not '- [ ] text', '- [x] text' or '- [>] text'"))
    if not tasks:
        findings.append(_finding("MISSING_TASKS", "tasks",
                                 "tasks list is required"))
    else:
        if len(tasks) < MIN_TASKS:
            findings.append(_finding("TOO_FEW_TASKS", "tasks",
                                     "at least %d tasks are required, found %d"
                                     % (MIN_TASKS, len(tasks))))
        if len(tasks) > MAX_TASKS:
            findings.append(_finding("TOO_MANY_TASKS", "tasks",
                                     "at most %d tasks are allowed, found %d"
                                     % (MAX_TASKS, len(tasks))))
        current = [t for t in tasks if t["status"] == "current"]
        if len(current) == 0:
            findings.append(_finding("NO_CURRENT", "tasks",
                                     "exactly one task must be current ('- [>]')"))
        elif len(current) > 1:
            findings.append(_finding("MULTIPLE_CURRENT", "tasks",
                                     "exactly one task must be current, found %d"
                                     % len(current)))
    return findings


def check_text(text):
    parsed = parse_goal(text)
    findings = check_parsed(parsed)
    return {"ok": not findings, "parsed": parsed, "findings": findings}


def check_file(path):
    p = Path(path)
    if not p.is_file():
        return {"file": str(path), "ok": False,
                "findings": [_finding("MISSING_FILE", str(path),
                                      "GOAL.md file not found")]}
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {"file": str(path), "ok": False,
                "findings": [_finding("UNREADABLE_FILE", str(path),
                                      "file unreadable: " + str(exc))]}
    result = check_text(text)
    return {"file": str(path), "ok": result["ok"],
            "task_count": len(result["parsed"]["tasks"]),
            "findings": result["findings"]}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or argv[0].startswith("-"):
        print(USAGE)
        return 2
    path = argv[0]
    try:
        result = check_file(path)
    except Exception as exc:  # never traceback
        result = {"file": path, "ok": False,
                  "findings": [_finding("ERROR", path, str(exc))]}
    print(json.dumps(result, indent=2, sort_keys=True))
    print("ok: " + str(result["ok"]).lower())
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
